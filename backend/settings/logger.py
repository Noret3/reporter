import logging
from logging import DEBUG, INFO

from settings.base import SETTINGS

LOGGER = logging.getLogger("reporter")
LOGGER.setLevel(DEBUG if SETTINGS.is_debug else INFO)
LOGGER.propagate = False

_console_handler = logging.StreamHandler()
_console_handler.setFormatter(
    logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
)
LOGGER.addHandler(_console_handler)
