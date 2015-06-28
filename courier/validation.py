import re

from voluptuous import Invalid


def not_match(pattern):
    def f(v):
        if not re.match(pattern, str(v)):
            return str(v)
        else:
            raise Invalid('Invalid')
    return f