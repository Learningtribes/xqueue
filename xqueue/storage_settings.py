"""Map retained deployment storage names onto Django 5.2 STORAGES backends.

Django 5.2 dropped ``DEFAULT_FILE_STORAGE``; ``StorageHandler`` reads only
``settings.STORAGES``. Production inventory still ships the bare alias ``S3``
(and older dotted ``S3Boto3Storage`` paths). Without an explicit ``STORAGES``
entry those values are ignored and uploads silently land on local disk.
"""

FILESYSTEM_STORAGE = 'django.core.files.storage.FileSystemStorage'


def storage_backend_path(path):
    """Resolve inventory aliases and removed django-storages backends.

    The ``xqueue`` Ansible role defaults ``XQUEUE_DEFAULT_FILE_STORAGE`` to null and
    renders it into ``DEFAULT_FILE_STORAGE``, so an unset value reaches this function
    as ``None``. Returning it unchanged would write ``BACKEND: None`` into
    ``STORAGES``, which crashes ``StorageHandler`` at first use, so fall back to the
    filesystem backend the base settings module already uses.
    """
    if not path:
        return FILESYSTEM_STORAGE
    return {
        'S3': 'storages.backends.s3.S3Storage',
        'S3Boto3Storage': 'storages.backends.s3.S3Storage',
        'storages.backends.s3boto3.S3Boto3Storage': 'storages.backends.s3.S3Storage',
        'storages.backends.s3boto.S3BotoStorage': 'storages.backends.s3.S3Storage',
    }.get(path, path)


def with_storage_backend(storages, alias, backend):
    """Replace one STORAGES alias without mutating the inherited dict."""
    result = dict(storages)
    result[alias] = {'BACKEND': storage_backend_path(backend)}
    return result
