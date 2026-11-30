import logging
import sys


def set_log() -> logging.Logger:
    logger = logging.getLogger("main_log")
    logger.setLevel(logging.INFO)
    handler = logging.StreamHandler(stream=sys.stdout)
    handler.setFormatter(logging.Formatter(fmt="{asctime} - {levelname} - {message}",
                         style = "{"))
    logger.addHandler(handler)
    logger.info("logger starts")
    return logger