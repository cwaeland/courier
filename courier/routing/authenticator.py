class APIAuthenticator(object):

    signer = None
    expiration = None

    def __init__(self, signer, expiration):
        self.signer = signer
        self.expiration = expiration

    def check_auth(self, api_obj, environ):
        (new_signature, credentials) = self._validate_signature(environ)
        api_obj.user_token = credentials[0]
        return new_signature, credentials

    # noinspection PyUnusedLocal
    def _validate_signature(self, environ):
        try:
            signature = environ["HTTP_AUTHORIZATION"]
        except KeyError:
            signature = ""
        credentials = self.signer.unsign(signature, max_age=self.expiration)
        return self.signer.sign(credentials), credentials.split(".")
