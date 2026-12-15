import os
from pathlib import Path
from uuid import uuid4

from xqueue.logsettings import get_logger_config
from xqueue.settings import *  # noqa: F401,F403 - test settings extend the base module

# Overridable so a container can keep the rotating log out of the bind-mounted checkout;
# production leaves it at the historical location inside the tree.
log_dir = Path(os.environ.get("XQUEUE_LOG_DIR") or REPO_PATH / "log")
os.makedirs(log_dir, exist_ok=True)

LOGGING = get_logger_config(log_dir,
                            logging_env="test",
                            dev_env=True,
                            debug=True)

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': os.environ.get('DB_NAME', 'xqueue'),
        'HOST': os.environ.get('DB_HOST', 'edx.devstack.mysql'),
        'PORT': os.environ.get('DB_PORT', '3306'),
        'USER': os.environ.get('DB_USER', ''),
        'PASSWORD': os.environ.get('DB_PASSWORD', ''),
        # Wrap all view methods in an atomic transaction automatically.
        'ATOMIC_REQUESTS': True,
        # MySQL 8 defaults to utf8mb4 and a binary collation; state it so a table created
        # here matches one created by the role rather than depending on server defaults.
        'OPTIONS': {'charset': 'utf8mb4'},
        # Django's runner would otherwise create test_<NAME>, and the application account holds
        # no global CREATE. Naming it explicitly lets the granted database be created up front.
        'TEST': {'CHARSET': 'utf8mb4', 'NAME': os.environ.get('DB_TEST_NAME') or None},
    }
}

# We set up the XQueue to send submissions to test_queue
# to a local port.  This must match the port we use
# when we set up passive grader stubs in integration tests.
TEST_XQUEUE_NAME = 'test_queue_%s' % uuid4().hex
XQUEUES[TEST_XQUEUE_NAME] = 'http://127.0.0.1:12348'

# Number of seconds to wait between checks for new submissions that need to be
# sent to an external grader.  Tests only delay for ~4 seconds, so we need to
# poll faster.
CONSUMER_DELAY = 1

# This skips the matlab tests.  If you have a key to run those tests,
# you can set it here, or add a config file / env variable support.
MATHWORKS_API_KEY = None

USERS = {"test_user": "password"}

# Not the historical settings.py default (removed as a public-repo hazard). Stable for tests only.
SECRET_KEY = 'test-only-xqueue-secret-key-not-for-deployment'
