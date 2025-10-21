"""Tests for validation functions"""
import pytest
from voluptuous import Invalid
from courier.validation import Email, not_match


class TestValidation:
    """Test validation functions"""

    def test_email_valid(self):
        """Test Email validator with valid emails"""
        assert Email("test@example.com") == "test@example.com"
        assert Email("user.name@domain.co.uk") == "user.name@domain.co.uk"
        assert Email("test+tag@example.com") == "test+tag@example.com"

    def test_email_invalid(self):
        """Test Email validator with invalid emails"""
        with pytest.raises(Invalid):
            Email("notanemail")

        with pytest.raises(Invalid):
            Email("@example.com")

        with pytest.raises(Invalid):
            Email("test@")

        with pytest.raises(Invalid):
            Email("test")

    def test_email_url_encoded(self):
        """Test Email validator with URL encoded input"""
        assert Email("test%40example.com") == "test@example.com"

    def test_not_match_valid(self):
        """Test not_match validator with non-matching input"""
        validator = not_match(r"^\d+$")  # Should not match pure numbers

        assert validator("abc") == "abc"
        assert validator("test123") == "test123"
        assert validator("abc def") == "abc def"

    def test_not_match_invalid(self):
        """Test not_match validator with matching input"""
        validator = not_match(r"^\d+$")  # Should not match pure numbers

        with pytest.raises(Invalid):
            validator("123")

        with pytest.raises(Invalid):
            validator("456789")
