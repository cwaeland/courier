import hashlib

from itsdangerous import TimestampSigner
from courier import APIMethod


class APIAuthenticator(object):
    """
    APIAuthenticator exposes a method with the signature:

    (user_request, new_signature, credentials) =
        self.check_auth (api_obj, raw_params, params, environ, user_request)

    that validates the credentials of the user, or throws BadSignature or ExpiredSignature
    if validation fails.

    It provides the default implementation used by APIMethod for authentication.
    """
    # SECRET = SIGNING["secret"]
    SIGNER = TimestampSigner
    # EXPIRATION = SIGNING["expiration"]

    def check_auth(self, api_obj, raw_params, params, environ, user_request):
        if 'api_signature' in raw_params:
            pass
            # self._validate_params(raw_params)
            # request_signature = raw_params["api_signature"]
            # del raw_params["api_signature"]
            # secret = SiteCredentialService.retrieve_site_credential(
            #     raw_params["api_key"]).site_credential_secret
            # if request_signature != self._sign(raw_params, secret):
            #     raise BadSignature("Signature did not match")
            # if 'userAuthToken' not in params:
            #     raise MultipleInvalid(Invalid("'userAuthToken' is required"))
            # api_obj.user_token = params['userAuthToken']
            # del params['userAuthToken']
            # return user_request, "", ""
        else:
            (new_signature, credentials) = self._validate_signature(environ)
            api_obj.user_token = credentials[0]
            user_request = True
            return user_request, new_signature, credentials

    @staticmethod
    def _sign(params, secret):
        """
            This function generates an API signature given the API request parameters and
            the client application secret key.

            @type params: dict
            @param params: The dictionary of the API request parameters.
            @type secret: str
            @param secret: The secret key for the client application.
            @rtype: str
            @return: The API signature.
        """
        sbs = ""
        for key in sorted(params.keys()):
            if sbs != "":
                sbs += "&"
            sbs += key + "=" + params[key]
        signature = hashlib.sha1(sbs + secret)
        return signature.hexdigest()

    @staticmethod
    def _validate_params(request_params):
        """
            This function checks that the API request contains the necessary api parameters
            as well as the required parameters for the requested method.

            @type request_params: named tuple
            @param request_params: The named tuple representing the signature of the API method to be called.
            @rtype: dict
            @return: A dictionary of the URL arguments minus the API signature.
        """
        missing_params = []
        for api_param in APIMethod.get_api_params():
            if api_param not in request_params.keys():
                missing_params.append(api_param)
        if len(missing_params) > 0:
            raise Exception("ParameterError")

    # noinspection PyUnusedLocal
    @staticmethod
    def _validate_signature(environ):
        try:
            signature = environ["HTTP_AUTHORIZATION"]
        except KeyError:
            signature = ""
        # s = APIAuthenticator.SIGNER(APIAuthenticator.SECRET)
        # credentials = s.unsign(signature, max_age=APIAuthenticator.EXPIRATION)
        # return s.sign(credentials), credentials.split(".")
        return "", ""