from xqueue.production import *  # noqa: F401,F403 - extends the production settings

if SWIFT_REGION_NAME:  # noqa: F405 - provided by xqueue.production
    SWIFT_EXTRA_OPTIONS = {'region_name': SWIFT_REGION_NAME}

# Swift container setup
SWIFT_CONTAINER_NAME = UPLOAD_BUCKET  # noqa: F405 - provided by xqueue.production
SWIFT_NAME_PREFIX = UPLOAD_PATH_PREFIX  # noqa: F405 - provided by xqueue.production
SWIFT_TEMP_URL_DURATION = UPLOAD_URL_EXPIRE  # noqa: F405 - provided by xqueue.production
