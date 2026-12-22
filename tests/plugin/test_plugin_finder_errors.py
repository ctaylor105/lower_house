"""PluginFinder raises when a plugin module fails to import, and skips only files it can't name as modules."""
import sys
from importlib import import_module

import pytest

from lowerhouse.plugin.plugin_container import PluginFinder, PluginImportError


@pytest.fixture
def plugin_root(tmp_path, monkeypatch):
    """A package root on sys.path with a 'plugins' folder; PluginFinder's class state restored afterwards."""
    root = tmp_path / 'lh_test_root'
    (root / 'plugins').mkdir(parents=True)
    monkeypatch.syspath_prepend(str(tmp_path))
    saved = PluginFinder.root_dir, PluginFinder.search_dirs, PluginFinder.import_paths
    PluginFinder.import_paths = set()
    PluginFinder(root, ['plugins'])
    yield root
    PluginFinder.root_dir, PluginFinder.search_dirs, PluginFinder.import_paths = saved
    for name in [name for name in sys.modules if name.startswith('lh_test_root')]:
        del sys.modules[name]


def find(root):
    return PluginFinder.find_spec('lh_test_root.anything', [str(root)])


def test_good_plugin_is_imported(plugin_root):
    (plugin_root / 'plugins' / 'good.py').write_text('LOADED = True\n')
    find(plugin_root)
    assert import_module('lh_test_root.plugins.good').LOADED


def test_missing_dependency_raises_naming_the_plugin(plugin_root):
    (plugin_root / 'plugins' / 'needs_dep.py').write_text('import lh_no_such_dependency\n')
    with pytest.raises(PluginImportError) as info:
        find(plugin_root)
    assert info.value.module == 'lh_test_root.plugins.needs_dep'
    assert 'lh_no_such_dependency' in str(info.value)
    assert isinstance(info.value.__cause__, ModuleNotFoundError)


def test_error_inside_plugin_raises(plugin_root):
    (plugin_root / 'plugins' / 'broken.py').write_text('raise RuntimeError("bad plugin")\n')
    with pytest.raises(PluginImportError, match='RuntimeError: bad plugin'):
        find(plugin_root)


def test_plugin_import_error_is_an_import_error(plugin_root):
    (plugin_root / 'plugins' / 'broken.py').write_text('from os import lh_no_such_name\n')
    with pytest.raises(ImportError):
        find(plugin_root)
