import traceback


class APIError(Exception):

    trace = ""
    source = ""
    name = ""

    def __init__(self, name, source=None):
        super(APIError, self).__init__()
        if source is not None:
            self.source = source
            self.trace = traceback.format_exc()
        self.name = name