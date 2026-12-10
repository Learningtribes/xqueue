"""Unit tests for the Django 5.2 STORAGES mapping helper (E6)."""
from django.test import SimpleTestCase

from xqueue.storage_settings import storage_backend_path, with_storage_backend


class StorageSettingsTests(SimpleTestCase):

    def test_bare_s3_alias_maps_to_s3storage(self):
        self.assertEqual(
            storage_backend_path('S3'),
            'storages.backends.s3.S3Storage',
        )

    def test_legacy_s3boto3_paths_map_to_s3storage(self):
        self.assertEqual(
            storage_backend_path('storages.backends.s3boto3.S3Boto3Storage'),
            'storages.backends.s3.S3Storage',
        )
        self.assertEqual(
            storage_backend_path('S3Boto3Storage'),
            'storages.backends.s3.S3Storage',
        )
        self.assertEqual(
            storage_backend_path('storages.backends.s3boto.S3BotoStorage'),
            'storages.backends.s3.S3Storage',
        )

    def test_unknown_path_passthrough(self):
        path = 'django.core.files.storage.FileSystemStorage'
        self.assertEqual(storage_backend_path(path), path)

    def test_unset_inventory_value_falls_back_to_filesystem_storage(self):
        """The `xqueue` Ansible role renders an unset XQUEUE_DEFAULT_FILE_STORAGE as null."""
        for unset in (None, ''):
            with self.subTest(value=unset):
                self.assertEqual(
                    storage_backend_path(unset),
                    'django.core.files.storage.FileSystemStorage',
                )

    def test_unset_inventory_value_never_writes_a_null_backend(self):
        storages = with_storage_backend({}, 'default', None)
        self.assertEqual(
            storages['default']['BACKEND'],
            'django.core.files.storage.FileSystemStorage',
        )

    def test_with_storage_backend_replaces_alias_without_mutating(self):
        original = {'default': {'BACKEND': 'old.Backend'}}
        updated = with_storage_backend(original, 'default', 'S3')
        self.assertEqual(
            updated['default']['BACKEND'],
            'storages.backends.s3.S3Storage',
        )
        self.assertEqual(original['default']['BACKEND'], 'old.Backend')

    def test_settings_module_projects_default_file_storage(self):
        from django.conf import settings
        self.assertIn('default', settings.STORAGES)
        self.assertEqual(
            settings.STORAGES['default']['BACKEND'],
            storage_backend_path(settings.DEFAULT_FILE_STORAGE),
        )
