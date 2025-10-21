"""Tests for APIMethod base class"""
import pytest
from courier.routing.api_method import APIMethod


class TestAPIMethod:
    """Test APIMethod utility functions"""

    def test_to_camel_case(self):
        """Test snake_case to camelCase conversion"""
        assert APIMethod._to_camel_case("user_name") == "userName"
        assert APIMethod._to_camel_case("user_id") == "userID"
        assert APIMethod._to_camel_case("first_name_last_name") == "firstNameLastName"
        assert APIMethod._to_camel_case("simple") == "simple"

    def test_to_underscore(self):
        """Test camelCase to snake_case conversion"""
        assert APIMethod._to_underscore("userName") == "user_name"
        assert APIMethod._to_underscore("userID") == "user_id"
        assert APIMethod._to_underscore("firstNameLastName") == "first_name_last_name"
        assert APIMethod._to_underscore("simple") == "simple"

    def test_to_alphanumeric_lowercase(self):
        """Test alphanumeric lowercase conversion"""
        assert APIMethod._to_alphanumeric_lowercase("Hello-World_123") == "helloworld123"
        assert APIMethod._to_alphanumeric_lowercase("Test@#$%") == "test"
        assert APIMethod._to_alphanumeric_lowercase("simple") == "simple"

    def test_parse_params(self):
        """Test URL parameter parsing"""
        # Test basic parsing
        params = APIMethod._parse_params("key1=value1&key2=value2")
        assert params == {"key1": "value1", "key2": "value2"}

        # Test URL decoding
        params = APIMethod._parse_params("name=John+Doe&email=test%40example.com")
        assert params == {"name": "John Doe", "email": "test@example.com"}

        # Test empty string
        params = APIMethod._parse_params("")
        assert params == {}

    def test_jsonify_datetime(self):
        """Test datetime serialization"""
        import datetime
        api_obj = APIMethod()

        dt = datetime.datetime(2025, 1, 1, 12, 0, 0)
        result = APIMethod.jsonify(api_obj, dt)
        assert isinstance(result, int)  # Should convert to Unix timestamp

    def test_jsonify_decimal(self):
        """Test Decimal serialization"""
        from decimal import Decimal
        api_obj = APIMethod()

        value = Decimal("123.45")
        result = APIMethod.jsonify(api_obj, value)
        assert result == 123.45
        assert isinstance(result, float)

    def test_jsonify_dict(self):
        """Test dictionary serialization with camelCase conversion"""
        api_obj = APIMethod()

        input_dict = {
            "user_name": "John",
            "user_id": 123,
            "is_active": True
        }

        result = APIMethod.jsonify(api_obj, input_dict)
        assert result == {
            "userName": "John",
            "userID": 123,
            "isActive": True
        }

    def test_jsonify_list(self):
        """Test list serialization"""
        api_obj = APIMethod()

        input_list = [
            {"user_name": "John"},
            {"user_name": "Jane"}
        ]

        result = APIMethod.jsonify(api_obj, input_list)
        assert result == [
            {"userName": "John"},
            {"userName": "Jane"}
        ]

    def test_inbound_transform(self):
        """Test inbound parameter transformation"""
        api_obj = APIMethod()

        request = {
            "params": {
                "userName": "John",
                "userID": 123,
                "isActive": True
            }
        }

        result = APIMethod.inbound(api_obj, request)
        assert result["request"]["params"] == {
            "user_name": "John",
            "user_id": 123,
            "is_active": True
        }

    def test_outbound_transform(self):
        """Test outbound response transformation"""
        api_obj = APIMethod()

        response = {
            "user_name": "John",
            "user_id": 123,
            "is_active": True
        }

        result = APIMethod.outbound(api_obj, response)
        assert result == {
            "userName": "John",
            "userID": 123,
            "isActive": True
        }
