import sys

from lowerhouse.plugin.plugin_container import PluginContainer


class TestFindPlugins:

    def test_plugin_module_import(self):
        import plugin_finder.plugin_finder
        assert 'plugin_finder.plugin.example_plugin' in sys.modules
        sys.meta_path.pop(0)

    def test_load_plugin(self):
        from plugin_finder.plugin.example_plugin import ExamplePlugin
        plugin = PluginContainer(object())
        assert isinstance(plugin, ExamplePlugin)