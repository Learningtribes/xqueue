"""Map retained deployment storage names onto Django 5.2 STORAGES backends.

Django 5.2 dropped ``DEFAULT_FILE_STORAGE``; ``StorageHandler`` reads only
``settings.STORAGES``. Production inventory still ships the bare alias ``S3``
(and older dotted ``S3Boto3Storage`` paths). Without an explicit ``STORAGES``
entry those values are ignored and uploads silently land on local disk.
"""


def storage_backend_path(path):
    """Resolve inventory aliases and removed django-storages backends."""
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
