import sys

from lowerhouse.plugin.plugin_container import PluginContainer, find_plugins
find_plugins(['plugin'])
import tests.plugin.plugin


class TestFindPlugins:

    def test_plugin_module_import(self):
        assert 'plugin.example_plugin' in sys.modules

    def test_load_plugin(self):
        from plugin.example_plugin import ExamplePlugin
        plugin = PluginContainer(object())
        assert isinstance(plugin, ExamplePlugin)