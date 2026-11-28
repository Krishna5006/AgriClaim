"""Security middleware for AgriClaim API."""
from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp
import time
import logging
from typing import Callable
from collections import defaultdict
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Add security headers to all responses."""
    
    async def dispatch(self, request: Request, call_next):
        """Add security headers."""
        response = await call_next(request)
        
        # Security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        
        # Content Security Policy
        csp = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline' 'unsafe-eval'; "
            "style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data: https:; "
            "font-src 'self' data:; "
            "connect-src 'self' https://api.openai.com https://generativelanguage.googleapis.com https://archive-api.open-meteo.com; "
            "frame-ancestors 'none';"
        )
        response.headers["Content-Security-Policy"] = csp
        
        # Only add HSTS in production with HTTPS
        if request.url.scheme == "https":
            response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        
        return response


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Simple in-memory rate limiter.
    
    For production, use Redis-based rate limiting with slowapi or similar.
    This implementation is suitable for development and small deployments.
    """
    
    def __init__(
        self,
        app: ASGIApp,
        requests_per_minute: int = 60,
        requests_per_hour: int = 1000
    ):
        super().__init__(app)
        self.requests_per_minute = requests_per_minute
        self.requests_per_hour = requests_per_hour
        self.minute_requests = defaultdict(list)  # IP -> [timestamps]
        self.hour_requests = defaultdict(list)
        logger.info(f"Rate limit: {requests_per_minute}/min, {requests_per_hour}/hour")
    
    async def dispatch(self, request: Request, call_next):
        """Check rate limits before processing request."""
        
        # Skip rate limiting for health checks
        if request.url.path in ["/api/health", "/", "/docs", "/openapi.json"]:
            return await call_next(request)
        
        # Get client IP
        client_ip = self._get_client_ip(request)
        now = datetime.now()
        
        # Clean old entries
        self._cleanup_old_entries(client_ip, now)
        
        # Check minute limit
        minute_count = len(self.minute_requests[client_ip])
        if minute_count >= self.requests_per_minute:
            logger.warning(f"Rate limit exceeded (minute): {client_ip} - {minute_count} requests")
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={
                    "detail": "Too many requests. Please try again later.",
                    "retry_after": 60
                },
                headers={"Retry-After": "60"}
            )
        
        # Check hour limit
        hour_count = len(self.hour_requests[client_ip])
        if hour_count >= self.requests_per_hour:
            logger.warning(f"Rate limit exceeded (hour): {client_ip} - {hour_count} requests")
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={
                    "detail": "Hourly request limit exceeded. Please try again later.",
                    "retry_after": 3600
                },
                headers={"Retry-After": "3600"}
            )
        
        # Record request
        self.minute_requests[client_ip].append(now)
        self.hour_requests[client_ip].append(now)
        
        # Process request
        response = await call_next(request)
        
        # Add rate limit headers
        response.headers["X-RateLimit-Limit-Minute"] = str(self.requests_per_minute)
        response.headers["X-RateLimit-Remaining-Minute"] = str(
            self.requests_per_minute - minute_count - 1
        )
        response.headers["X-RateLimit-Limit-Hour"] = str(self.requests_per_hour)
        response.headers["X-RateLimit-Remaining-Hour"] = str(
            self.requests_per_hour - hour_count - 1
        )
        
        return response
    
    def _get_client_ip(self, request: Request) -> str:
        """Extract client IP from request."""
        # Check X-Forwarded-For header (behind proxy)
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        
        # Check X-Real-IP header
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip
        
        # Fallback to direct client
        return request.client.host if request.client else "unknown"
    
    def _cleanup_old_entries(self, client_ip: str, now: datetime):
        """Remove entries older than the time window."""
        minute_ago = now - timedelta(minutes=1)
        hour_ago = now - timedelta(hours=1)
        
        # Clean minute entries
        self.minute_requests[client_ip] = [
            ts for ts in self.minute_requests[client_ip]
            if ts > minute_ago
        ]
        
        # Clean hour entries
        self.hour_requests[client_ip] = [
            ts for ts in self.hour_requests[client_ip]
            if ts > hour_ago
        ]
        
        # Remove empty entries to prevent memory leak
        if not self.minute_requests[client_ip]:
            del self.minute_requests[client_ip]
        if not self.hour_requests[client_ip]:
            del self.hour_requests[client_ip]


class ErrorSanitizationMiddleware(BaseHTTPMiddleware):
    """Sanitize error responses to avoid leaking sensitive information."""
    
    async def dispatch(self, request: Request, call_next):
        """Catch exceptions and return sanitized errors."""
        try:
            response = await call_next(request)
            return response
        except Exception as e:
            logger.error(f"Unhandled exception: {type(e).__name__}: {str(e)}", exc_info=True)
            
            # In production, don't expose internal error details
            from app.config import settings
            if settings.app_env == "production":
                return JSONResponse(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    content={
                        "detail": "An internal error occurred. Please try again later."
                    }
                )
            else:
                # In development, show more details for debugging
                return JSONResponse(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    content={
                        "detail": "Internal server error",
                        "error_type": type(e).__name__,
                        "error_message": str(e)
                    }
                )


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Log all requests for monitoring and debugging."""
    
    async def dispatch(self, request: Request, call_next):
        """Log request and response details."""
        start_time = time.time()
        
        # Log request
        logger.info(f"→ {request.method} {request.url.path} from {request.client.host if request.client else 'unknown'}")
        
        # Process request
        response = await call_next(request)
        
        # Calculate duration
        duration = (time.time() - start_time) * 1000  # milliseconds
        
        # Log response
        logger.info(
            f"← {request.method} {request.url.path} "
            f"→ {response.status_code} ({duration:.0f}ms)"
        )
        
        # Add timing header
        response.headers["X-Response-Time"] = f"{duration:.0f}ms"
        
        return response
