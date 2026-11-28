"""Evidence service for file handling and validation."""
import os
import uuid
import shutil
from typing import Optional, Tuple
from PIL import Image
import io
import logging

logger = logging.getLogger(__name__)


class EvidenceService:
    """Service for evidence file operations."""
    
    # Allowed MIME types
    ALLOWED_MIME_TYPES = {
        'image/jpeg': '.jpg',
        'image/png': '.png',
        'image/webp': '.webp'
    }
    
    # Magic bytes for validation
    MAGIC_BYTES = {
        b'\xFF\xD8\xFF': 'image/jpeg',
        b'\x89\x50\x4E\x47': 'image/png',
        b'RIFF': 'image/webp',  # WebP starts with RIFF
    }
    
    def __init__(self, upload_dir: str, max_size_mb: int = 10):
        self.upload_dir = upload_dir
        self.max_size_bytes = max_size_mb * 1024 * 1024
    
    def validate_file(self, file_bytes: bytes, declared_mime: str) -> Tuple[bool, Optional[str]]:
        """
        Validate file type and size.
        
        Returns:
            (is_valid, error_message)
        """
        # Check size
        if len(file_bytes) > self.max_size_bytes:
            return False, f"File too large. Maximum size: {self.max_size_bytes / 1024 / 1024}MB"
        
        # Check declared MIME type
        if declared_mime not in self.ALLOWED_MIME_TYPES:
            return False, f"Invalid file type: {declared_mime}. Allowed: JPEG, PNG, WebP"
        
        # Verify magic bytes
        detected_mime = self._detect_mime_from_magic_bytes(file_bytes)
        if not detected_mime:
            return False, "Could not verify file type"
        
        # Check if declared matches detected
        if declared_mime != detected_mime:
            return False, f"File type mismatch. Declared: {declared_mime}, Detected: {detected_mime}"
        
        return True, None
    
    def _detect_mime_from_magic_bytes(self, file_bytes: bytes) -> Optional[str]:
        """Detect MIME type from magic bytes."""
        for magic, mime in self.MAGIC_BYTES.items():
            if file_bytes.startswith(magic):
                return mime
        
        # Special check for WebP (starts with RIFF, then WEBP at byte 8)
        if file_bytes.startswith(b'RIFF') and len(file_bytes) > 12:
            if file_bytes[8:12] == b'WEBP':
                return 'image/webp'
        
        return None
    
    def save_evidence(
        self,
        incident_id: int,
        file_bytes: bytes,
        mime_type: str,
        original_filename: Optional[str] = None
    ) -> Tuple[str, str]:
        """
        Save evidence file with secure random filename.
        
        Returns:
            (storage_filename, sanitized_original_filename)
        """
        # Generate secure filename
        extension = self.ALLOWED_MIME_TYPES.get(mime_type, '.jpg')
        storage_filename = f"{uuid.uuid4()}{extension}"
        
        # Sanitize original filename
        sanitized_original = self._sanitize_filename(original_filename) if original_filename else None
        
        # Create incident directory
        incident_dir = os.path.join(self.upload_dir, str(incident_id))
        os.makedirs(incident_dir, exist_ok=True)
        
        # Save file
        file_path = os.path.join(incident_dir, storage_filename)
        with open(file_path, 'wb') as f:
            f.write(file_bytes)
        
        logger.info(f"Saved evidence: {file_path}")
        
        return storage_filename, sanitized_original
    
    def _sanitize_filename(self, filename: str) -> str:
        """Sanitize filename to prevent path traversal."""
        # Remove directory components
        filename = os.path.basename(filename)
        
        # Remove dangerous characters
        dangerous_chars = ['..', '/', '\\', '\0', '<', '>', ':', '"', '|', '?', '*']
        for char in dangerous_chars:
            filename = filename.replace(char, '_')
        
        # Limit length
        if len(filename) > 255:
            filename = filename[:255]
        
        return filename
    
    def generate_thumbnail(
        self,
        incident_id: int,
        storage_filename: str,
        max_size: Tuple[int, int] = (300, 300)
    ) -> Optional[str]:
        """
        Generate thumbnail for image.
        
        Returns:
            Thumbnail path or None if failed
        """
        try:
            # Source file path
            source_path = os.path.join(self.upload_dir, str(incident_id), storage_filename)
            
            # Create thumbnail directory
            thumb_dir = os.path.join(self.upload_dir, str(incident_id), "thumbs")
            os.makedirs(thumb_dir, exist_ok=True)
            
            # Thumbnail path
            thumb_path = os.path.join(thumb_dir, storage_filename)
            
            # Open and resize image
            with Image.open(source_path) as img:
                # Convert to RGB if necessary (for PNG with transparency)
                if img.mode in ('RGBA', 'LA', 'P'):
                    img = img.convert('RGB')
                
                # Create thumbnail
                img.thumbnail(max_size, Image.Resampling.LANCZOS)
                
                # Save as JPEG (smaller size)
                thumb_path_jpg = thumb_path.rsplit('.', 1)[0] + '.jpg'
                img.save(thumb_path_jpg, 'JPEG', quality=85, optimize=True)
                
                logger.info(f"Generated thumbnail: {thumb_path_jpg}")
                return thumb_path_jpg
                
        except Exception as e:
            logger.error(f"Failed to generate thumbnail: {e}")
            return None
    
    def get_file_path(self, incident_id: int, storage_filename: str) -> str:
        """Get full file path."""
        return os.path.join(self.upload_dir, str(incident_id), storage_filename)
    
    def get_thumbnail_path(self, incident_id: int, storage_filename: str) -> Optional[str]:
        """Get thumbnail path if exists."""
        # Try with original extension
        thumb_path = os.path.join(self.upload_dir, str(incident_id), "thumbs", storage_filename)
        if os.path.exists(thumb_path):
            return thumb_path
        
        # Try with .jpg extension
        thumb_path_jpg = thumb_path.rsplit('.', 1)[0] + '.jpg'
        if os.path.exists(thumb_path_jpg):
            return thumb_path_jpg
        
        return None
