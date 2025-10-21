import re
import urllib.parse

from voluptuous import Invalid


def Email(value):
    value = urllib.parse.unquote(value)
    if not re.match(r'[^@]+@[^@]+\.[^@]+', value):
        raise Invalid('Invalid')
    return str(value)


def not_match(pattern):
    def f(v):
        if not re.match(pattern, str(v)):
            return str(v)
        else:
            raise Invalid('Invalid')
    return f