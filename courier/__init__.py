import os
import inspect
import pkgutil
import collections
import json

from werkzeug.routing import Map, Rule
from werkzeug.wrappers import Request, Response
from werkzeug.exceptions import HTTPException, MethodNotAllowed, NotFound
from courier.routing.api_method import APIMethod
from courier.courier_base import CourierBase


class Courier(CourierBase):

    def __init__(self, web_root_path, web_root_name):
        self.url_map = Map()
        self.routes = {}  # Store route -> handler mapping
        self.web_root_name = web_root_name
        service_list = []

        if os.path.isdir(web_root_path):
            mod_list = os.listdir(web_root_path)
            for mod in mod_list:
                if mod != "__init__.py" and mod != ".svn":
                    if os.path.exists(os.path.join(web_root_path, "__init__.py")):
                        service_list.append(mod)
            for service in service_list:
                if service != ".svn" and service.find(".pyc") == -1 and service.find(".html") == -1 and \
                        service.find(".DS_Store") == -1:
                    self.build_routing_table(service)

        # Add special routes
        self.url_map.add(Rule('/routes', methods=['GET'], endpoint='return_routes'))
        self.routes['return_routes'] = self.return_routes

    def __call__(self, environ, start_response):
        """WSGI application entry point"""
        request = Request(environ)

        # Handle OPTIONS requests for CORS
        if request.method == 'OPTIONS':
            return self.options_request(request, start_response)

        adapter = self.url_map.bind_to_environ(environ)

        try:
            endpoint, values = adapter.match()
            handler = self.routes.get(endpoint)

            if handler:
                # Update environ with routing args for compatibility
                environ['wsgiorg.routing_args'] = ([], values)
                return handler(environ, start_response)
            else:
                return self.response_404(environ, start_response)

        except MethodNotAllowed:
            return self.response_405(environ, start_response)
        except NotFound:
            return self.response_404(environ, start_response)
        except HTTPException as e:
            return e(environ, start_response)

    @staticmethod
    def options_request(request, start_response):
        """Handle OPTIONS requests for CORS"""
        status = "200 OK"
        output = b""
        response_headers = [
            ('Content-type', 'text/plain'),
            ('Allow', 'OPTIONS, GET, HEAD, POST, PUT, DELETE, TRACE'),
            ('Access-Control-Allow-Origin', '*'),
            ('Access-Control-Max-Age', '3600'),
            ('Access-Control-Allow-Methods', 'OPTIONS, GET, HEAD, POST, PUT, DELETE, TRACE'),
            ('Access-Control-Allow-Headers', 'Content-type, Content-Length, Authorization'),
            ('Content-Length', str(len(output)))
        ]
        start_response(status, response_headers)
        return [output]

    @staticmethod
    def response_404(environ, start_response):
        """Handle 404 Not Found"""
        status = "404 Not Found"
        output = b""
        response_headers = [
            ('Access-Control-Allow-Origin', '*'),
            ('Content-Length', str(len(output)))
        ]
        start_response(status, response_headers)
        return [output]

    @staticmethod
    def response_405(environ, start_response):
        """Handle 405 Method Not Allowed"""
        status = "405 Method Not Allowed"
        output = b""
        response_headers = [
            ('Access-Control-Allow-Origin', '*'),
            ('Content-Length', str(len(output)))
        ]
        start_response(status, response_headers)
        return [output]

    def return_routes(self, environ, start_response):
        """Return all registered routes"""
        status = "200 OK"
        output_dict = collections.OrderedDict()

        for rule in self.url_map.iter_rules():
            if rule.endpoint != 'return_routes':
                path = rule.rule
                methods = sorted(rule.methods - {'HEAD', 'OPTIONS'})

                if path not in output_dict:
                    output_dict[path] = []

                handler = self.routes.get(rule.endpoint)
                location = None

                if handler:
                    try:
                        location = f"{handler.__module__}.{handler.__qualname__}"
                    except AttributeError:
                        try:
                            location = f"{handler.__self__.__class__.__module__}.{handler.__self__.__class__.__name__}.{handler.__name__}"
                        except AttributeError:
                            location = str(handler)

                for method in methods:
                    output_dict[path].append(f"{method}:{location}")

        output = json.dumps(output_dict, indent=4, separators=(',', ': ')).encode('utf-8')
        response_headers = [
            ('Content-Type', 'application/json'),
            ('Content-Length', str(len(output)))
        ]
        start_response(status, response_headers)
        return [output]

    def build_routing_table(self, web_root_package):
        """Build routing table from package structure"""
        try:
            m = __import__(web_root_package, fromlist=["*"])
        except ImportError:
            return

        func_list = self.load_modules(web_root_package, m, {}, False)

        for route in func_list:
            api_obj = route["class"](route["route_schema"])
            handler = getattr(api_obj, route["method"])

            # Create unique endpoint name
            endpoint = f"{route['class'].__module__}.{route['class'].__name__}.{route['method']}"

            # Add route to Werkzeug Map
            self.url_map.add(Rule(
                route["path"],
                methods=[route["route_param"].upper()],
                endpoint=endpoint
            ))

            # Store handler
            self.routes[endpoint] = handler

    def translate_path(self, module_path, ancestors, route_start):
        """Translate module path to URL path"""
        path_parts = module_path.replace("%s." % self.web_root_name, '').split('.')
        base_list = []
        path_list = []
        schema_parts = []

        for path_part in path_parts:
            base_list.append(path_part)
            base_part = ".".join(base_list)

            if ancestors.get(base_part):
                api_classes = inspect.getmembers(ancestors.get(base_part), lambda _a: inspect.isclass(_a))
                for name, api_class in api_classes:
                    if issubclass(api_class, APIMethod) and name not in ["APIMethod", api_class.exclude_name()] and \
                            api_class.is_detail():
                        if api_class.get_route_param():
                            path_list.append("{%s}" % api_class.get_route_param())
                            if ".".join(path_parts) != base_part:
                                schema_parts.append(api_class.get_base_schema())
                    elif issubclass(api_class, APIMethod) and name not in ["APIMethod", api_class.exclude_name()]:
                        path_list.append(path_part)
            else:
                path_list.append(path_part)

        route_path = "/%s/" % "/".join(path_list)
        route_path = "/%s%s" % (route_start, route_path) if route_start is not None else route_path
        return route_path, schema_parts

    def save_route(self, func_list, m, path, ancestors):
        """Save route from module"""
        try:
            api_classes = inspect.getmembers(m, lambda _a: inspect.isclass(_a))
            for name, api_class in api_classes:
                if issubclass(api_class, APIMethod) and name not in ["APIMethod", api_class.exclude_name()]:
                    api_obj = api_class()
                    for api_method in api_obj.remotely_accessible_methods():
                        func = getattr(api_obj, api_method)
                        ancestors[m.__name__.replace("%s." % self.web_root_name, '')] = m
                        route_path, route_schema = self.translate_path(path, ancestors, api_obj.start_path())
                        func_list.insert(0, {
                            "class": api_class,
                            "method": api_method,
                            "route_schema": route_schema,
                            "route_param": func.__dict__["_http_method"],
                            "path": route_path
                        })
        except AttributeError:
            pass
        return m

    def load_modules(self, path, m, ancestors, add_path=True):
        """Recursively load modules from package"""
        func_list = []
        if add_path:
            m = self.save_route(func_list, m, path, ancestors)

        for importer, modname, ispkg in pkgutil.walk_packages(path=m.__path__):
            try:
                m = __import__("%s.%s" % (path, modname), fromlist=["*"])
            except ImportError:
                continue

            if ispkg:
                service_name = m.__name__.replace("%s." % self.web_root_name, '')
                ancestors[service_name] = m
                func_list = self.load_modules("%s.%s" % (path, modname), m, ancestors) + func_list
                del ancestors[service_name]
            else:
                self.save_route(func_list, m, "%s.%s" % (path, modname), ancestors)

        return func_list
