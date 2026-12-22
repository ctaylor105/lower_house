from lowerhouse.plugin.plugin_container import register, direct_register, delete, PluginContainer, get_plugins
from lowerhouse.plugin.plugin_cache import PluginCache


class BaseA:
    pass


class ChildAA(BaseA):
    pass


class ChildAB(BaseA):
    pass


class BaseB:
    pass


class ChildBA(BaseB):
    pass


class ChildBB(BaseB):
    pass


class Container(PluginContainer):
    default = 'PluginA'


class ChildContainer(Container):
    pass


@register(BaseA, Container)
class PluginA:

    def __init__(self, *args, **kwargs):
        pass


@register(ChildAB, Container)
class PluginB:

    def __init__(self, *args, **kwargs):
        pass


@register((ChildBB, ChildBA), Container)
class PluginC:

    def __init__(self, *args, **kwargs):
        pass


plugins = {BaseA: PluginA,
           ChildAB: PluginB,
           ChildBA: PluginC,
           ChildBB: PluginC}


class TestRegister:

    def test_plugin_library(self):
        assert get_plugins()[Container] == plugins

    def test_get_plugin_with_container_key_error(self):
        assert isinstance(Container(BaseA()), PluginA)

    def test_get_plugin_without_container_key_error(self):
        assert isinstance(Container(ChildAB()), PluginB)

    def test_get_parent_base_plugin(self):
        assert isinstance(Container(ChildAA()), PluginA)

    def test_multi_plugin_BB(self):
        assert isinstance(Container(ChildBB()), PluginC)

    def test_multi_plugin_BA(self):
        assert isinstance(Container(ChildBA()), PluginC)


class TestContainer:

    def test_disassociate_plugin_true(self):
        assert Container.disassociate(BaseA) == {BaseA: PluginA}

    def test_disassociate_plugin_false(self):
        assert Container.disassociate(ChildAA) == {ChildAA: False}

    def test_disassociate_multi_plugin(self):
        Container.disassociate(ChildBB)
        assert isinstance(Container(ChildBA()), PluginC)

    def test_register_plugin_A(self):
        Container.register(BaseA, PluginA)
        assert isinstance(Container(BaseA()), PluginA)


class TestDelete:

    def test_delete_container(self):
        delete(Container)
        assert Container not in get_plugins()

    def test_delete_container_error(self):
        assert delete(PluginContainer) == {}


class TestDirectRegister:

    def test_register_plugins(self):
        direct_register(plugins, Container)
        assert get_plugins()[Container] == plugins


class TestChildContainer:

    def test_child_contains_plugins(self):
        assert isinstance(ChildContainer(BaseA()), PluginA)


class TestPluginCache:

    def test_container_cls_cached(self):
        obj = BaseA()
        plugin_cache = PluginCache(obj, Container)
        plugin_cache.get_plugin()
        plugin = plugin_cache._plugin_cache[Container][BaseA]
        assert plugin is PluginA

    def test_return_cached_plugin(self):
        obj = BaseA()
        plugin_cache = PluginCache(obj, Container)
        plugin_cache.get_plugin()
        plugin = plugin_cache.get_plugin()
        assert isinstance(plugin, PluginA)


class NoInitContainer(PluginContainer):
    pass


class NoInitObject:
    pass


@register(NoInitObject, NoInitContainer)
class NoInitPlugin:
    """No __init__ of its own: created without the object."""


def test_plugin_without_init_is_created_without_the_object():
    assert isinstance(NoInitContainer(NoInitObject()), NoInitPlugin)
