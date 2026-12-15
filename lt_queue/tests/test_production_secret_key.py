"""`xqueue.production` must not run on the public development SECRET_KEY.

`settings.py` ships a development key and the repository is public. Stage reads its real
settings from the YAML named by ``XQUEUE_CFG``; a deployment whose YAML omits SECRET_KEY used to
start silently on the published key and sign sessions and CSRF tokens with it.
"""
import importlib
import os
import sys
import tempfile
from pathlib import Path
from unittest import mock

from django.core.exceptions import ImproperlyConfigured
from django.test import SimpleTestCase

PRODUCTION = 'xqueue.production'
COMMON_YAML = """
LOG_DIR: {log_dir}
LOGGING_ENV: test
SYSLOG_SERVER: localhost
LOCAL_LOGLEVEL: INFO
NEWRELIC_LICENSE_KEY: ''
DATABASES:
  default:
    ENGINE: django.db.backends.sqlite3
    NAME: ':memory:'
    USER: ''
    PASSWORD: ''
    HOST: ''
    PORT: ''
"""


class ProductionSecretKeyTests(SimpleTestCase):
    shard = 1

    def setUp(self):
        super().setUp()
        self.directory = Path(tempfile.mkdtemp())
        self.addCleanup(self._remove_directory)
        self.addCleanup(sys.modules.pop, PRODUCTION, None)

    def _remove_directory(self):
        for entry in self.directory.iterdir():
            entry.unlink()
        self.directory.rmdir()

    def _import_production(self, extra_yaml=''):
        config = self.directory / 'xqueue.yml'
        config.write_text(COMMON_YAML.format(log_dir=self.directory) + extra_yaml, encoding='utf-8')
        sys.modules.pop(PRODUCTION, None)
        with mock.patch.dict(os.environ, {'XQUEUE_CFG': str(config)}):
            return importlib.import_module(PRODUCTION)

    def test_refuses_when_yaml_omits_secret_key(self):
        """Ambient XQUEUE_SECRET_KEY must not satisfy production if YAML has no SECRET_KEY."""
        with mock.patch.dict(os.environ, {'XQUEUE_SECRET_KEY': 'ambient-sidecar-key'}, clear=False):
            with self.assertRaises(ImproperlyConfigured):
                self._import_production()

    def test_refuses_an_empty_string_in_the_yaml(self):
        with self.assertRaises(ImproperlyConfigured):
            self._import_production('SECRET_KEY: ""\n')

    def test_refuses_an_empty_key(self):
        """The configuration role renders an unset XQUEUE_SECRET_KEY as null."""
        with self.assertRaises(ImproperlyConfigured):
            self._import_production('SECRET_KEY: null\n')

    def test_uses_the_key_from_the_yaml(self):
        module = self._import_production('SECRET_KEY: deployment-specific-test-key\n')
        self.assertEqual(module.SECRET_KEY, 'deployment-specific-test-key')
