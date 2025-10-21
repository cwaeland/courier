import re
import json
import urllib.parse
import types
import inspect
import datetime

from decimal import Decimal
from voluptuous import Schema, All, MultipleInvalid
from itsdangerous import BadSignature, SignatureExpired
from courier.courier_base import CourierBase
from courier.routing.exc import APIError
from courier.routing.response_generator import APIResponseGenerator


class APIMethod(CourierBase):
    """
        APIMethod
        =========
        The base class from which all API classes inherit from.  All methods are invisible to the API
        unless they a decorator using the public decorator implemented by this class.
    """

    logger = None
    default_response_generator = APIResponseGenerator()

    def __init__(self, ancestor_params=None):
        """
            Create an API object to handle an API request.
        """
        self.user_token = None
        self.ancestor_params = ancestor_params

    @classmethod
    def get_route_param_methods(cls):
        if cls.is_detail():
            return ["delete", "get", "post"]
        return []

    @classmethod
    def get_route_param(cls):
        if cls.get_base_schema() is not None and cls.is_detail():
            for k in cls.get_base_schema().keys():
                return k.__str__()
        return None

    @staticmethod
    def get_base_schema():
        return {}

    @staticmethod
    def is_detail():
        return False

    @staticmethod
    def exclude_name():
        return "APIMethod"

    @staticmethod
    def start_path():
        return None

    @staticmethod
    def public(http_method, api_schema=None, requires_auth=True, authenticator=None,
               response_generator=default_response_generator, **add_params):
        def inner_public(api_method):
            """
                A decorator method which adds a '_public' attribute to the function.  This helps us to determine
                whether a function contained in APIMethod instance should be remotely accessible.
            """
            # noinspection PyBroadException
            def wsgi_response(*args):
                if len(args) >= 3 and isinstance(args[2], types.BuiltinMethodType) and \
                        args[2].__name__ == "start_response":
                    api_obj = args[0]
                    environ = args[1]
                    start_response = args[2]
                    status = "200 OK"
                    params = {}
                    try:
                        api_obj.client_ip = environ['REMOTE_ADDR']
                        vargs, kwargs = environ['wsgiorg.routing_args']
                        request_method = environ["REQUEST_METHOD"]
                        # we have to do this because angular will automatically strip DELETE HTTP
                        # calls of content-type headers since a delete method has no message body
                        content_type = environ["CONTENT_TYPE"] if request_method != "DELETE" else None
                        params = APIMethod._parse_params(environ["QUERY_STRING"])
                        new_signature = None
                        post_params = {}
                        post_params_raw = environ["wsgi.input"].read()
                        if "post_data" in params:
                            post_params = json.loads(params['post_data'])
                            del params['post_data']
                        elif post_params_raw != '':
                            if content_type.find('application/json') != -1:
                                post_params = json.loads(post_params_raw)
                            else:
                                post_params = APIMethod._parse_params(post_params_raw, False)
                        params.update(post_params)
                        if requires_auth:
                            auth = authenticator if authenticator is not None else api_obj.get_default_auth()
                            if auth:
                                CourierBase.get_logger().error(auth)
                                (new_signature, credentials) = auth.check_auth(api_obj, environ)
                        params.update(kwargs)
                        for param in params:
                            if type(params[param]) == str:
                                if params[param].isdigit():
                                    params[param] = int(params[param])
                                else:
                                    params[param] = str(params[param])
                        params = api_obj.validate_schema(api_obj, api_schema, params, request_method)
                        request = {"params": params}
                        request.update(api_obj.process_acl(api_obj.user_token, params, **add_params))
                        output = response_generator.generate_response(api_obj.outbound(api_obj, api_obj.cleanup(
                            api_method, **api_obj.inbound(api_obj, request))), new_signature)
                    except ValueError as e:
                        status = "400 Bad Request"
                        output = APIMethod._generate_error(str(e), "ValueError")
                    except APIError as e:
                        status = "400 Bad Request"
                        output = APIMethod._generate_error(str(e.source), e.name)
                    except (BadSignature, SignatureExpired):
                        status = "403 Forbidden"
                        output = APIMethod._generate_error("Signature is missing or has expired.", "SignatureError")
                    except MultipleInvalid as e:
                        status = "422 Unprocessable Entity"
                        output = APIMethod._generate_error(str(e), "ParamError")
                    except Exception:
                        status = "500 Internal Server Error"
                        APIMethod.get_logger().error("%s\n%s" % (status, APIMethod.format_exception()))
                        output = APIMethod._generate_error("", "FatalError")
                    response_headers = response_generator.generate_response_headers(output, params)
                    start_response(status, response_headers)
                    return [output]
                else:
                    return api_method(*args)
            setattr(wsgi_response, "_public", True)
            setattr(wsgi_response, "_http_method", http_method)
            return wsgi_response
        return inner_public

    def remotely_accessible_methods(self):
        """
            This function uses introspection to return a list of functions that have the '_public' attribute
            and are available for external use.
        """
        methods = []
        for name, m in inspect.getmembers(self, inspect.ismethod):
            if "_public" in m.__func__.__dict__:
                methods.append(name)
        return methods

    @staticmethod
    def cleanup(func, **func_params):
        result = func(**func_params)
        return result

    @staticmethod
    def _parse_params(request, decode=True):
        """
            This function converts the URL arguments string into a dictionary.

            @type request: str
            @param request: The URL argument string
            @type decode: boolean
            @param decode: If True, URL argument values will be decoded.
            @rtype: dict
            @return: A dictionary of the URL arguments.
        """
        params = {}
        query_string = request.split("&")
        if len(query_string) > 0 and query_string[0] != '':
            for param in query_string:
                keyval = param.split("=")
                if len(keyval) == 2:
                    if decode:
                        params[keyval[0]] = urllib.parse.unquote_plus(keyval[1])
                    else:
                        params[keyval[0]] = keyval[1]
        return params

    @staticmethod
    def get_default_auth():
        return None

    @staticmethod
    def process_acl(user_token, params, **add_params):
        return {}

    @staticmethod
    def _generate_error(msg, code):
        """
            This method generates an API error response.

            @type msg: str
            @param: The error message to be returned.
            @type code: str
            @param code: The error code to be returned.
            @rtype: str
            @return: A JSON string containing the error response.
        """
        return json.dumps({
            "status": "error",
            "code": code,
            "message": msg,
            "return_value": None
        })

    @staticmethod
    def _to_alphanumeric_lowercase(name):
        pattern = re.compile('[\W_]+')
        return pattern.sub('', name).lower()

    @staticmethod
    def _to_camel_case(name):
        """
            Helper function to convert underscored names to camel case.

            @type name: str
            @param name: str The name to be converted to camel case.
            @rtype: str
            @return: The name in camel case.
        """
        if not isinstance(name, str):
            name = str(name)
        name_parts = name.split("_")
        transformed_name = name_parts[0]
        for name_part in name_parts[1:]:
            if name_part == "id":
                transformed_name += "ID"
            else:
                transformed_name += name_part.capitalize()
        return transformed_name

    @staticmethod
    def _to_underscore(name):
        """
            Helper function to convert underscored names to camel case.

            @type name: str
            @param name: The name to be converted to underscored format.
            @rtype: str
            @return: The name in underscored format.
        """
        name = name.replace("ID", "Id")
        parts = re.findall('[a-zA-Z][^A-Z]*', name)
        transformed_name = parts[0].lower()
        for part in parts[1:]:
            transformed_name += "_%s" % part.lower()
        return transformed_name

    @staticmethod
    def inbound(api_obj, request):
        transformed_params = {}
        for key, value in request["params"].items():
            transformed_params[APIMethod._to_underscore(key)] = value
        request["params"] = transformed_params
        return {
            "self": api_obj,
            "request": request
        }

    @staticmethod
    def get_inbound_exclude_schema():
        return []

    @staticmethod
    def outbound(api_obj, response):
        outbound_response = {}
        for key, value in response.items():
            outbound_response[APIMethod._to_camel_case(key)] = \
                APIMethod.jsonify(api_obj, value)
        return outbound_response

    @staticmethod
    def jsonify(api_obj, element):
        if isinstance(element, dict):
            json_dict = {}
            for key, value in element.items():
                json_dict[APIMethod._to_camel_case(key)] = APIMethod.jsonify(api_obj, value)
            return json_dict
        elif isinstance(element, list) or isinstance(element, set):
            json_list = []
            for item in element:
                json_list.append(APIMethod.jsonify(api_obj, item))
            return json_list
        elif isinstance(element, datetime.datetime):
            return int(element.strftime("%s"))
        elif isinstance(element, Decimal):
            return float(element)
        extra_json_types = api_obj.get_extra_json_types()
        for extra_json_type in extra_json_types:
            if isinstance(element, extra_json_type["instance"]):
                return APIMethod.jsonify(
                    api_obj,
                    extra_json_type["callable"](api_obj, element)
                )
        return element

    @staticmethod
    def get_extra_json_types():
        return []

    @staticmethod
    def get_outbound_exclude_schema():
        return []

    @staticmethod
    def get_model():
        pass

    @staticmethod
    def get_outbound_expand_schema():
        return []

    # noinspection PyUnresolvedReferences
    @staticmethod
    def generate_schema_from_model(api_obj, exclude_list=None):
        return {}

    @staticmethod
    def _combine_schema(schema, new_schema):
        for key in new_schema:
            key_string = str(key)

            # validation rule already exists as a string
            if key_string in schema:
                old_value = schema[key_string]
                del schema[key_string]

                # validation rule contains nothing new
                if new_schema[key] is None:
                    schema[key] = old_value
                # validation rule combines with existing rule
                else:
                    schema[key] = All(old_value, new_schema[key])
            elif new_schema[key] is not None:
                schema[key] = new_schema[key]
        return schema

    @staticmethod
    def validate_schema(api_obj, api_schema, params, request_method):
        schema_dict = {}

        # add model specific schema
        if api_obj.get_model() is not None and request_method.lower() != "get":
            exclude_list = api_obj.get_inbound_exclude_schema()
            api_obj_schema = api_obj.generate_schema_from_model(api_obj, exclude_list)
            schema_dict = APIMethod._combine_schema(schema_dict, api_obj_schema)

        # add ancestor schema
        if api_obj.ancestor_params is not None:
            for ancestor_param in api_obj.ancestor_params:
                schema_dict = APIMethod._combine_schema(schema_dict, ancestor_param)

        # add base schema
        if request_method.lower() in api_obj.get_route_param_methods() \
                and api_obj.get_base_schema() is not None:
            schema_dict = APIMethod._combine_schema(schema_dict, api_obj.get_base_schema())

        # add request specific schema
        if api_schema is not None:
            schema_dict = APIMethod._combine_schema(schema_dict, api_schema)

        # perform validation
        request_schema = Schema(schema_dict)
        return request_schema(params)
