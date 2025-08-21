from lowerhouse.plugin.plugin_container import PluginContainer, register


@register(object, PluginContainer)
class ExamplePlugin:

    def __init__(self, obj):
        self.obj = obj

    def __repr__(self):
        return self.__class__.__name__