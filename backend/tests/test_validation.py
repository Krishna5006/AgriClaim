"""Tests for input validation utilities."""
import pytest
from app.middleware.validation import InputSanitizer, FileValidator


class TestInputSanitizer:
    """Tests for input sanitization."""
    
    def test_sanitize_string_basic(self):
        """Test basic string sanitization."""
        result = InputSanitizer.sanitize_string("  test string  ")
        assert result == "test string"
    
    def test_sanitize_string_null_bytes(self):
        """Test removal of null bytes."""
        result = InputSanitizer.sanitize_string("test\x00string")
        assert result == "teststring"
    
    def test_sanitize_string_length_limit(self):
        """Test string length limiting."""
        long_string = "a" * 2000
        result = InputSanitizer.sanitize_string(long_string, max_length=100)
        assert len(result) == 100
    
    def test_sanitize_string_empty(self):
        """Test empty string sanitization."""
        result = InputSanitizer.sanitize_string("")
        assert result == ""
    
    def test_sanitize_phone_basic(self):
        """Test phone number sanitization."""
        result = InputSanitizer.sanitize_phone("+91-9876543210")
        assert result == "+91-9876543210"
    
    def test_sanitize_phone_removes_invalid_chars(self):
        """Test that invalid characters are removed."""
        result = InputSanitizer.sanitize_phone("+91-98765-ABC-43210")
        assert "ABC" not in result
    
    def test_validate_coordinates_valid(self):
        """Test valid coordinate validation."""
        is_valid, error = InputSanitizer.validate_coordinates(30.0668, 79.0193)
        assert is_valid is True
        assert error == ""
    
    def test_validate_coordinates_invalid_latitude(self):
        """Test invalid latitude."""
        is_valid, error = InputSanitizer.validate_coordinates(100.0, 79.0193)
        assert is_valid is False
        assert "latitude" in error.lower()
    
    def test_validate_coordinates_invalid_longitude(self):
        """Test invalid longitude."""
        is_valid, error = InputSanitizer.validate_coordinates(30.0668, 200.0)
        assert is_valid is False
        assert "longitude" in error.lower()
    
    def test_validate_coordinates_edge_cases(self):
        """Test coordinate edge cases."""
        # North Pole
        is_valid, _ = InputSanitizer.validate_coordinates(90.0, 0.0)
        assert is_valid is True
        
        # South Pole
        is_valid, _ = InputSanitizer.validate_coordinates(-90.0, 0.0)
        assert is_valid is True
        
        # Date line
        is_valid, _ = InputSanitizer.validate_coordinates(0.0, 180.0)
        assert is_valid is True
        
        is_valid, _ = InputSanitizer.validate_coordinates(0.0, -180.0)
        assert is_valid is True
    
    def test_validate_date_string_valid(self):
        """Test valid date string formats."""
        # YYYY-MM-DD
        is_valid, error = InputSanitizer.validate_date_string("2026-11-28")
        assert is_valid is True, f"Date validation failed: {error}"
        
        # ISO 8601 with time
        is_valid, error = InputSanitizer.validate_date_string("2026-11-28T15:30:00")
        assert is_valid is True, f"Date with time validation failed: {error}"
    
    def test_validate_date_string_invalid(self):
        """Test invalid date strings."""
        is_valid, error = InputSanitizer.validate_date_string("not-a-date")
        assert is_valid is False
        assert "format" in error.lower()
        
        is_valid, error = InputSanitizer.validate_date_string("32/13/2026")
        assert is_valid is False


class TestFileValidator:
    """Tests for file validation."""
    
    def test_sanitize_filename_basic(self):
        """Test basic filename sanitization."""
        result = FileValidator.sanitize_filename("test file.jpg")
        assert result == "test_file.jpg"
    
    def test_sanitize_filename_removes_path(self):
        """Test that path components are removed."""
        result = FileValidator.sanitize_filename("/path/to/file.jpg")
        assert result == "file.jpg"
        
        result = FileValidator.sanitize_filename("../../etc/passwd")
        assert ".." not in result
    
    def test_sanitize_filename_special_chars(self):
        """Test that special characters are replaced."""
        result = FileValidator.sanitize_filename("file@#$.jpg")
        assert "@" not in result
        assert "#" not in result
        assert "$" not in result
    
    def test_sanitize_filename_length_limit(self):
        """Test filename length limiting."""
        long_name = "a" * 150 + ".jpg"
        result = FileValidator.sanitize_filename(long_name)
        assert len(result) <= 105  # 100 + ".jpg"
    
    def test_sanitize_filename_preserves_extension(self):
        """Test that file extension is preserved."""
        result = FileValidator.sanitize_filename("test.PDF")
        assert result.endswith(".pdf")
    
    def test_sanitize_filename_safe_chars(self):
        """Test that safe characters are preserved."""
        result = FileValidator.sanitize_filename("test-file_123.jpg")
        assert result == "test-file_123.jpg"
