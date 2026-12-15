"""Local Python 3.13 settings for the devstack sidecar.

`xqueue.production` reads a YAML file named by `XQUEUE_CFG`; a development run must not need one.
Every value here comes from the process environment, which the sidecar supplies as a mounted 0600
file, so nothing is written to disk and no credential lives in a checked-in config file.

The database and `USERS` are read from the environment rather than inherited, because the base
module ships a SQLite database and a placeholder queue that a run must never use.
"""
import json
import os

from xqueue.logsettings import get_logger_config
from xqueue.settings import *  # noqa: F401,F403 - this module extends the base settings


def required(name):
    value = os.environ.get(name)
    if not value:
        raise RuntimeError('Set the %s environment variable' % name)
    return value


def json_setting(name):
    return json.loads(os.environ.get(name) or '{}')


DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': required('DB_NAME'),
        'HOST': required('DB_HOST'),
        'PORT': os.environ.get('DB_PORT', '3306'),
        'USER': required('DB_USER'),
        'PASSWORD': os.environ.get('DB_PASSWORD', ''),
        'ATOMIC_REQUESTS': True,
        'OPTIONS': {'charset': 'utf8mb4'},
    }
}


# One `auth_user` row per key. The LMS authenticates with the same name and password, so both
# sides read this same blob rather than each deriving its own.
USERS = json_setting('USERS')
XQUEUES = json_setting('XQUEUES')
SECRET_KEY = required('XQUEUE_SECRET_KEY')

LOG_DIR = os.environ.get('XQUEUE_LOG_DIR') or str(ENV_ROOT / 'log')
os.makedirs(LOG_DIR, exist_ok=True)
LOGGING = get_logger_config(LOG_DIR, logging_env='devstack', dev_env=True, debug=True)
