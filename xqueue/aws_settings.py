import logging

from xqueue.production import *  # noqa: F401,F403 - deprecated alias for xqueue.production

logging.error("aws_settings is deprecated, please use xqueue.production instead")
