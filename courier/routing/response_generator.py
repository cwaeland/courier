import json


class APIResponseGenerator(object):
    """
        APIResponseGenerator exposes methods with the signatures:

        response_headers = self.generate_response_headers (output, params)
        response = self.generate_response (return_value, signature=None, msg=None)

        It provides the default implementation used by APIMethod for generating responses.
    """

    # noinspection PyUnusedLocal
    @staticmethod
    def generate_response_headers(output, params):
        response_headers = [
            ('Content-type', 'application/json'),
            ('Allow', 'OPTIONS, GET, HEAD, POST, PUT, DELETE, TRACE'),
            ('Access-Control-Allow-Origin', '*'),
            ('Access-Control-Max-Age', '3600'),
            ('Access-Control-Allow-Methods', 'OPTIONS, GET, HEAD, POST, PUT, DELETE, TRACE'),
            ('Access-Control-Allow-Headers', 'Content-type, Content-Length, Authorization'),
            ('Content-Length', str(len(output)))
        ]
        return response_headers

    @staticmethod
    def generate_response(return_value, signature=None, msg=None):
        """
            This method generates a successful API response.

            @type return_value: str
            @param return_value: The JSON encoded response result of the API call.
            @type msg: str
            @param msg: The API message, if any, to be returned.
            @rtype: str
            @return: A JSON string of the success response.
        """
        return json.dumps({
            "status": "success",
            "code": None,
            "message": msg,
            "signature": signature,
            "return_value": return_value
        })
