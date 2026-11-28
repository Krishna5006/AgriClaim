"""Input validation middleware and utilities."""
from fastapi import UploadFile
from typing import List
import logging

# Try to import python-magic, but make it optional
try:
    import magic
    MAGIC_AVAILABLE = True
except ImportError:
    MAGIC_AVAILABLE = False
    logging.warning("python-magic not available. File type detection will use basic checks only.")

logger = logging.getLogger(__name__)

# Allowed MIME types for file uploads
ALLOWED_MIME_TYPES = {
    # Images
    "image/jpeg",
    "image/jpg",
    "image/png",
    "image/gif",
    "image/webp",
    "image/bmp",
    "image/tiff",
    # Audio
    "audio/wav",
    "audio/wave",
    "audio/x-wav",
    "audio/mp3",
    "audio/mpeg",
    "audio/mp4",
    "audio/m4a",
    "audio/x-m4a",
    "audio/webm",
    "audio/ogg",
    "audio/flac",
    # Video
    "video/mp4",
    "video/mpeg",
    "video/quicktime",
    "video/x-msvideo",
    "video/webm",
    # Documents
    "application/pdf",
    "application/msword",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}

# File extensions mapped to MIME types
ALLOWED_EXTENSIONS = {
    # Images
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".gif": "image/gif",
    ".webp": "image/webp",
    ".bmp": "image/bmp",
    ".tiff": "image/tiff",
    # Audio
    ".wav": "audio/wav",
    ".mp3": "audio/mp3",
    ".m4a": "audio/m4a",
    ".webm": "audio/webm",
    ".ogg": "audio/ogg",
    ".flac": "audio/flac",
    # Video
    ".mp4": "video/mp4",
    ".mov": "video/quicktime",
    ".avi": "video/x-msvideo",
    # Documents
    ".pdf": "application/pdf",
    ".doc": "application/msword",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}


class FileValidator:
    """Validate uploaded files for security."""
    
    @staticmethod
    async def validate_file(
        file: UploadFile,
        max_size_mb: int = 10,
        allowed_types: set = ALLOWED_MIME_TYPES
    ) -> tuple[bool, str]:
        """
        Validate uploaded file.
        
        Args:
            file: FastAPI UploadFile object
            max_size_mb: Maximum file size in MB
            allowed_types: Set of allowed MIME types
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        
        # Check filename
        if not file.filename:
            return False, "Missing filename"
        
        # Sanitize filename (remove path traversal attempts)
        if ".." in file.filename or "/" in file.filename or "\\" in file.filename:
            logger.warning(f"Path traversal attempt detected: {file.filename}")
            return False, "Invalid filename"
        
        # Check file extension
        filename_lower = file.filename.lower()
        extension = None
        for ext in ALLOWED_EXTENSIONS:
            if filename_lower.endswith(ext):
                extension = ext
                break
        
        if not extension:
            return False, f"File extension not allowed. Allowed: {', '.join(ALLOWED_EXTENSIONS.keys())}"
        
        # Read file content for validation
        content = await file.read()
        file_size = len(content)
        
        # Reset file pointer for later use
        await file.seek(0)
        
        # Check file size
        max_size_bytes = max_size_mb * 1024 * 1024
        if file_size > max_size_bytes:
            return False, f"File too large. Maximum size: {max_size_mb}MB"
        
        if file_size == 0:
            return False, "File is empty"
        
        # Verify MIME type using magic bytes
        try:
            if MAGIC_AVAILABLE:
                # Use python-magic to detect actual file type
                mime_type = magic.from_buffer(content, mime=True)
            else:
                # Fallback to basic magic byte checking
                mime_type = check_magic_bytes(content)
                if mime_type == 'unknown':
                    # Can't verify, trust the extension
                    mime_type = ALLOWED_EXTENSIONS[extension]
                    logger.warning(f"Cannot verify MIME type (libmagic not available), trusting extension: {extension}")
            
            # Validate detected MIME type
            if mime_type not in allowed_types:
                logger.warning(f"MIME type mismatch: claimed={file.content_type}, detected={mime_type}")
                return False, f"File type not allowed: {mime_type}"
            
            # Additional check: ensure extension matches MIME type category
            expected_category = ALLOWED_EXTENSIONS[extension].split('/')[0]
            detected_category = mime_type.split('/')[0]
            
            if expected_category != detected_category:
                logger.warning(
                    f"Category mismatch: file={file.filename}, "
                    f"extension={extension} ({expected_category}), "
                    f"detected={mime_type} ({detected_category})"
                )
                return False, "File extension does not match file content"
            
        except Exception as e:
            logger.error(f"Error validating file MIME type: {e}")
            # In case of error, do basic magic byte check
            detected = check_magic_bytes(content)
            if detected != 'unknown':
                mime_type = detected
            else:
                return False, "Could not validate file type"
        
        return True, ""
    
    @staticmethod
    def sanitize_filename(filename: str) -> str:
        """
        Sanitize filename for safe storage.
        
        - Removes path components
        - Removes dangerous characters
        - Limits length
        - Preserves extension
        """
        import re
        import os
        
        # Get filename only (no path)
        filename = os.path.basename(filename)
        
        # Get extension
        name, ext = os.path.splitext(filename)
        
        # Remove any non-alphanumeric characters except dash, underscore, and dot
        name = re.sub(r'[^a-zA-Z0-9_-]', '_', name)
        
        # Limit length (preserve space for extension)
        max_name_length = 100
        if len(name) > max_name_length:
            name = name[:max_name_length]
        
        # Ensure extension is lowercase
        ext = ext.lower()
        
        return f"{name}{ext}"


class InputSanitizer:
    """Sanitize user inputs to prevent injection attacks."""
    
    @staticmethod
    def sanitize_string(value: str, max_length: int = 1000) -> str:
        """
        Sanitize string input.
        
        - Removes null bytes
        - Trims whitespace
        - Limits length
        """
        if not value:
            return ""
        
        # Remove null bytes
        value = value.replace('\x00', '')
        
        # Trim whitespace
        value = value.strip()
        
        # Limit length
        if len(value) > max_length:
            value = value[:max_length]
        
        return value
    
    @staticmethod
    def sanitize_phone(phone: str) -> str:
        """
        Sanitize phone number.
        
        Keeps only: digits, +, -, (, ), and spaces
        """
        import re
        if not phone:
            return ""
        
        # Keep only allowed characters
        sanitized = re.sub(r'[^0-9+\-() ]', '', phone)
        
        # Limit length
        return sanitized[:20]
    
    @staticmethod
    def validate_coordinates(latitude: float, longitude: float) -> tuple[bool, str]:
        """
        Validate GPS coordinates.
        
        Args:
            latitude: Latitude (-90 to 90)
            longitude: Longitude (-180 to 180)
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not isinstance(latitude, (int, float)) or not isinstance(longitude, (int, float)):
            return False, "Coordinates must be numbers"
        
        if not -90 <= latitude <= 90:
            return False, f"Invalid latitude: {latitude}. Must be between -90 and 90"
        
        if not -180 <= longitude <= 180:
            return False, f"Invalid longitude: {longitude}. Must be between -180 and 180"
        
        return True, ""
    
    @staticmethod
    def validate_date_string(date_str: str) -> tuple[bool, str]:
        """
        Validate date string format.
        
        Accepts: YYYY-MM-DD, ISO 8601
        """
        from datetime import datetime
        
        if not date_str:
            return False, "Date string is empty"
        
        # Try ISO formats
        formats = [
            "%Y-%m-%d",               # Date only: 2026-11-28
            "%Y-%m-%dT%H:%M:%S",      # With time: 2026-11-28T15:30:00
            "%Y-%m-%dT%H:%M:%S.%f",   # With microseconds: 2026-11-28T15:30:00.123456
        ]
        
        for fmt in formats:
            try:
                datetime.strptime(date_str, fmt)
                return True, ""
            except ValueError:
                # Try parsing just the prefix for formats with varying length
                try:
                    if 'T' in fmt and 'T' in date_str:
                        # For ISO formats, try parsing up to seconds
                        prefix = date_str.split('.')[0]  # Remove microseconds if present
                        if fmt == "%Y-%m-%dT%H:%M:%S":
                            datetime.strptime(prefix, fmt)
                            return True, ""
                except:
                    pass
                continue
        
        return False, f"Invalid date format. Expected YYYY-MM-DD or ISO 8601"


# Magic number checks for common file types
FILE_SIGNATURES = {
    # Images
    b'\xFF\xD8\xFF': 'image/jpeg',
    b'\x89PNG\r\n\x1a\n': 'image/png',
    b'GIF87a': 'image/gif',
    b'GIF89a': 'image/gif',
    b'RIFF': 'image/webp',  # Note: WebP files start with RIFF
    # PDF
    b'%PDF': 'application/pdf',
    # Audio
    b'ID3': 'audio/mp3',
    b'\xFF\xFB': 'audio/mp3',
    b'\xFF\xF3': 'audio/mp3',
    b'\xFF\xF2': 'audio/mp3',
    b'RIFF': 'audio/wav',  # WAV files also start with RIFF
}


def check_magic_bytes(content: bytes) -> str:
    """
    Check file magic bytes to detect file type.
    
    Args:
        content: File content bytes
        
    Returns:
        Detected MIME type or 'unknown'
    """
    for signature, mime_type in FILE_SIGNATURES.items():
        if content.startswith(signature):
            # Special handling for RIFF (can be WAV or WebM)
            if signature == b'RIFF' and len(content) > 12:
                # Check RIFF subtype
                if content[8:12] == b'WAVE':
                    return 'audio/wav'
                elif content[8:12] == b'WEBP':
                    return 'image/webp'
            return mime_type
    
    return 'unknown'
