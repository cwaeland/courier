import sys
import traceback
import logging


class CourierBase(object):

    logger = None
    handler = None
    level = None

    @classmethod
    def get_logger(cls):
        if cls.logger is None:
            logging.basicConfig(format="%(asctime)s %(name)s:%(lineno)d %(levelname)s %(message)s", datefmt="error")
            cls.logger = logging.getLogger(cls.__module__)
            if cls.handler is not None:
                cls.logger.propagate = False
                cls.logger.addHandler(cls.handler)
            if cls.level is not None:
                cls.logger.setLevel(cls.level)
        return cls.logger

    @staticmethod
    def format_exception():
        exc_type, exc_value, exc_traceback = sys.exc_info()
        exc_parts = traceback.format_exception(exc_type, exc_value, exc_traceback)
        exc_output = []
        for exc_part in exc_parts:
            exc_output.append("  %s" % exc_part.replace('\n    ', '\n      '))
        exc_output[-1] = exc_output[-1].replace('\n', '')
        return "".join(exc_output)

    @classmethod
    def set_handler(cls, handler):
        cls.handler = handler

    @classmethod
    def set_level(cls, level):
        cls.level = level
