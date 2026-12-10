"""Settings modules must import under Python 3, where implicit relative imports are gone.

`xqueue.production` is the module Stage runs, and it is the one settings module no test
loads directly (it reads a YAML file named by ``XQUEUE_CFG``). A leftover
``from settings import *`` there raises ``ModuleNotFoundError`` only at deploy time, so
the import graph is asserted here by parsing every settings module instead of importing
the ones that need a config file or the process environment.
"""
import ast
from pathlib import Path

from django.test import SimpleTestCase

SETTINGS_DIR = Path(__file__).resolve().parents[2] / 'xqueue'


def _bare_sibling_imports(path, siblings):
    """Sibling module names imported without the ``xqueue.`` package prefix.

    On Python 2 a bare ``from settings import *`` resolved against the directory of the
    importing module; Python 3 does not, so such a line fails at import time.
    """
    tree = ast.parse(path.read_text(encoding='utf-8'), filename=str(path))
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name.split('.')[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            names.add(node.module.split('.')[0])
    return names & siblings


class SettingsImportGraphTests(SimpleTestCase):
    shard = 1

    def test_no_settings_module_relies_on_implicit_relative_imports(self):
        settings_files = sorted(SETTINGS_DIR.glob('*.py'))
        self.assertTrue(settings_files, 'no settings modules found')
        siblings = {path.stem for path in settings_files} - {'__init__'}

        offenders = {}
        for path in settings_files:
            bare = _bare_sibling_imports(path, siblings)
            if bare:
                offenders[path.name] = sorted(bare)

        self.assertEqual(
            offenders, {},
            'These settings modules import sibling modules by bare name, which only '
            'resolves on Python 2. Use "from xqueue.<module> import ...": %r' % offenders,
        )
