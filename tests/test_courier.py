"""Tests for Courier routing system"""
import pytest
import os
import sys
import tempfile
import shutil
from courier import Courier
from courier.routing.api_method import APIMethod


class TestCourier:
    """Test Courier routing functionality"""

    @pytest.fixture
    def temp_web_root(self):
        """Create a temporary web root directory for testing"""
        temp_dir = tempfile.mkdtemp()
        web_root = os.path.join(temp_dir, "api")
        os.makedirs(web_root)

        # Create __init__.py
        with open(os.path.join(web_root, "__init__.py"), "w") as f:
            f.write("")

        # Add to Python path
        sys.path.insert(0, temp_dir)

        yield web_root, "api"

        # Cleanup
        sys.path.remove(temp_dir)
        shutil.rmtree(temp_dir)

    def test_courier_initialization(self, temp_web_root):
        """Test Courier initialization"""
        web_root, web_root_name = temp_web_root
        courier = Courier(web_root, web_root_name)

        assert courier is not None
        assert courier.url_map is not None
        assert courier.web_root_name == web_root_name

    def test_courier_routes_endpoint(self, temp_web_root):
        """Test the /routes endpoint"""
        web_root, web_root_name = temp_web_root
        courier = Courier(web_root, web_root_name)

        # Create a mock WSGI environ
        environ = {
            'REQUEST_METHOD': 'GET',
            'PATH_INFO': '/routes',
            'QUERY_STRING': '',
            'SERVER_NAME': 'localhost',
            'SERVER_PORT': '8080',
            'wsgi.url_scheme': 'http',
            'wsgi.input': None,
        }

        responses = []
        statuses = []

        def start_response(status, headers):
            statuses.append(status)
            responses.append(headers)

        result = courier(environ, start_response)

        assert statuses[0] == "200 OK"
        assert len(result) > 0

    def test_courier_options_request(self, temp_web_root):
        """Test OPTIONS request handling for CORS"""
        web_root, web_root_name = temp_web_root
        courier = Courier(web_root, web_root_name)

        environ = {
            'REQUEST_METHOD': 'OPTIONS',
            'PATH_INFO': '/any-path',
            'QUERY_STRING': '',
            'SERVER_NAME': 'localhost',
            'SERVER_PORT': '8080',
            'wsgi.url_scheme': 'http',
        }

        responses = []
        statuses = []

        def start_response(status, headers):
            statuses.append(status)
            responses.append(headers)

        result = courier(environ, start_response)

        assert statuses[0] == "200 OK"
        # Check for CORS headers
        headers_dict = dict(responses[0])
        assert 'Access-Control-Allow-Origin' in headers_dict
        assert headers_dict['Access-Control-Allow-Origin'] == '*'

    def test_courier_404_handling(self, temp_web_root):
        """Test 404 Not Found response"""
        web_root, web_root_name = temp_web_root
        courier = Courier(web_root, web_root_name)

        environ = {
            'REQUEST_METHOD': 'GET',
            'PATH_INFO': '/nonexistent',
            'QUERY_STRING': '',
            'SERVER_NAME': 'localhost',
            'SERVER_PORT': '8080',
            'wsgi.url_scheme': 'http',
            'wsgi.input': None,
        }

        responses = []
        statuses = []

        def start_response(status, headers):
            statuses.append(status)
            responses.append(headers)

        result = courier(environ, start_response)

        assert statuses[0] == "404 Not Found"
