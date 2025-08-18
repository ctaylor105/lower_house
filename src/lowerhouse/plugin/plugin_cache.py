from __future__ import annotations

from typing import Optional

from lowerhouse.mixins.copy import Copyable


class PluginCache(Copyable):

    _plugin_cache: dict[type, dict[type, Optional[type]]] = {}

    def __init__(self, obj: object, container: type):
        """
        Instance to hold the Plugin Container and produce a parent object plugin
        :param obj: parent object
        :param container: Plugin Container
        """
        self.obj = obj
        self.container = container
        self._plugin = None

    def _cache_plugin(self):
        cls = self.obj.__class__
        if self.container not in self._plugin_cache:
            # Sort initially by plugin container, then class
            self._plugin_cache[self.container] = {}
        if cls not in self._plugin_cache[self.container]:
            plugin = self.container(self.obj)
            self._plugin = plugin
            if plugin is not None:
                # Cache type if plugin exists
                plugin = plugin.__class__
            self._plugin_cache[self.container][cls] = plugin
        else:
            plugin = self._plugin_cache[self.container][cls]
            # Check plugin is not None
            if plugin is None:
                pass
            # Check for obj_init flag to see if obj should be passed to init
            elif getattr(plugin, 'obj_init'):
                self._plugin = self._plugin_cache[self.container][cls](self.obj)
            else:
                self._plugin = self._plugin_cache[self.container][cls]()

    def get_plugin(self):
        if self._plugin is None:
            self._cache_plugin()
        return self._plugin

    def __getstate__(self):
        # Remove cached plugins to prevent any pickling errors
        key = '_plugin'
        state = self.__dict__.copy()
        if key in self.__dict__:
            state[key] = None
        return state
