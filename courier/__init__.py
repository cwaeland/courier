import os
import inspect
import pkgutil
import collections
import json

from selector import Selector
from courier.routing.api_method import APIMethod
from courier.courier_base import CourierBase


class Courier(CourierBase):

    def __init__(self, web_root_path, web_root_name):
        self.app = Selector()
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
                    self.app.slurp(self.build_routing_table(service))
        self.app.status405 = Courier.response_405
        self.app.add("/routes", GET=self.return_routes)
        self.app.add("{route:any}", OPTIONS=self.options_request)

    def __call__(self, environ, start_response):
        return self.app(environ, start_response)

    # noinspection PyUnusedLocal
    @staticmethod
    def options_request(start_response):
        status = "200 OK"
        output = ""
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

    # noinspection PyUnusedLocal
    @staticmethod
    def response_405(environ, start_response):
        status = "405 Method Not Allowed"
        output = ""
        response_headers = [
            ('Access-Control-Allow-Origin', '*')
        ]
        start_response(status, response_headers)
        return [output]

    # noinspection PyUnusedLocal,PyBroadException
    def return_routes(self, environ, start_response):
        status = "200 OK"
        output = collections.OrderedDict()
        response_headers = []
        start_response(status, response_headers)
        for mapping in self.app.mappings:
            pattern = str(mapping[0].pattern)
            pattern = pattern.replace('\\/', '/')
            pattern = pattern.replace('^', '')
            pattern = pattern.replace('$', '')
            pattern = pattern.replace('(?P', '')
            pattern = pattern.replace('[/.]+)', '')
            methods = []
            if pattern not in output:
                output[pattern] = []
            for method, value in mapping[1].items():
                function_name = None
                class_name = None
                try:
                    function_name = str(value.__name__)
                except Exception:
                    pass
                try:
                    class_name = str(value.__self__.__class__.__module__)
                except Exception:
                    pass
                location = class_name if class_name is not None else function_name
                output[pattern].append("%s:%s" % (method, location))
        return [json.dumps(output, indent=4, separators=(',', ': '))]

    def build_routing_table(self, web_root_package):
        slurp_list = []
        try:
            m = __import__(web_root_package, fromlist=["*"])
        except ImportError:
            return slurp_list
        func_list = self.load_modules(web_root_package, m, {}, False)
        for route in func_list:
            api_obj = route["class"](route["route_schema"])
            slurp_list.append((route["path"], {route["route_param"].upper(): getattr(api_obj, route["method"])}))
        return slurp_list

    def translate_path(self, module_path, ancestors, route_start):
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
