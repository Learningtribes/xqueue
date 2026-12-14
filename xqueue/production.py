import codecs
import os
from os import environ

import yaml
# Normally you should not import ANYTHING from Django directly
# into your settings, but ImproperlyConfigured is an exception.
from django.core.exceptions import ImproperlyConfigured

from xqueue.logsettings import get_logger_config
from xqueue.settings import *  # noqa: F401,F403 - extends the base settings module


def get_env_setting(setting):
    """ Get the environment setting or return exception """
    try:
        return environ[setting]
    except KeyError:
        error_msg = "Set the %s env variable" % setting
        raise ImproperlyConfigured(error_msg)


# Keep track of the names of settings that represent dicts. Instead of overriding the values in settings.py,
# the values read from disk should UPDATE the pre-configured dicts.
DICT_UPDATE_KEYS = ()

CONFIG_FILE = get_env_setting('XQUEUE_CFG')
BUNDLED_SECRET_KEY = SECRET_KEY
with codecs.open(CONFIG_FILE, encoding='utf-8') as f:
    config_from_yaml = yaml.safe_load(f)

    # Remove the items that should be used to update dicts, and apply them separately rather
    # than pumping them into the local vars.
    dict_updates = {key: config_from_yaml.pop(key, None) for key in DICT_UPDATE_KEYS}

    for key, value in dict_updates.items():
        if value:
            vars()[key].update(value)

    vars().update(config_from_yaml)

# settings.py carries a development key, and this repository is public, so a deployment that
# forgets to set its own would sign sessions and CSRF tokens with a key anyone can read.
if not SECRET_KEY or SECRET_KEY == BUNDLED_SECRET_KEY:
    raise ImproperlyConfigured("Set SECRET_KEY in the %s file; the bundled key is public" % CONFIG_FILE)

LOGGING = get_logger_config(LOG_DIR,
                            logging_env=LOGGING_ENV,
                            syslog_addr=(SYSLOG_SERVER, 514),
                            local_loglevel=LOCAL_LOGLEVEL,
                            debug=False)

# The normal database user does not have enough permissions to run migrations.
# Migrations are run with separate credentials, given as DB_MIGRATION_*
# environment variables
DATABASES['default'].update({
    'ENGINE': os.environ.get('DB_MIGRATION_ENGINE', DATABASES['default']['ENGINE']),
    'USER': os.environ.get('DB_MIGRATION_USER', DATABASES['default']['USER']),
    'PASSWORD': os.environ.get('DB_MIGRATION_PASS', DATABASES['default']['PASSWORD']),
    'NAME': os.environ.get('DB_MIGRATION_NAME', DATABASES['default']['NAME']),
    'HOST': os.environ.get('DB_MIGRATION_HOST', DATABASES['default']['HOST']),
    'PORT': os.environ.get('DB_MIGRATION_PORT', DATABASES['default']['PORT']),
})

# These are shared variables used by whatever storage backend we have
AWS_STORAGE_BUCKET_NAME = UPLOAD_BUCKET
AWS_LOCATION = UPLOAD_PATH_PREFIX
AWS_QUERYSTRING_EXPIRE = UPLOAD_URL_EXPIRE

# Rebuild after YAML may have set DEFAULT_FILE_STORAGE (often the bare alias
# "S3"). Without this, Django 5.2 keeps FileSystemStorage and file-carrying
# submissions write to local disk with no warning.
STORAGES = with_storage_backend(STORAGES, 'default', DEFAULT_FILE_STORAGE)

# To use newrelic agent from a management command, we need the app name and the license key
# In order to register the agent with the license key it needs to be in the environment (or an otherwise
# unused config file) before the later import of the agent by the command.
if not os.environ.get('NEW_RELIC_LICENSE_KEY', '') and NEWRELIC_LICENSE_KEY:
    os.environ['NEW_RELIC_LICENSE_KEY'] = NEWRELIC_LICENSE_KEY
