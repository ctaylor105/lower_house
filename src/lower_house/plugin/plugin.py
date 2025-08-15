from __future__ import annotations

import sys
import inspect
import logging
from importlib import import_module
from importlib.abc import MetaPathFinder, Loader
from pathlib import Path
from typing import Type, Sequence

from src.lower_house.helpers.file_helpers import find

logger = logging.getLogger(__name__)
_plugins: dict[Type[PluginContainer], dict] = {}


class PluginContainer:
    """
    Returns a given plugin based on the object type.

    Child containers inherit plugins from their parent container.  Plugins are searched for in the order of the
    cls.mro()
    """

    plugins = _plugins

    def __new__(cls, obj, *args, **kwargs):
        plugin = cls.get_plugin(cls, obj, *args, **kwargs)
        return plugin

    @staticmethod
    def get_plugin(container: Type[PluginContainer], obj, *args, **kwargs):
        cls = type(obj)
        for _container in container.mro():
            if issubclass(_container, PluginContainer) and _container in _plugins:
                for _cls in cls.mro():
                    if _cls in _plugins[_container]:
                        plugin_cls = _plugins[_container][_cls]
                        if plugin_cls.obj_init:
                            return plugin_cls(obj, *args, **kwargs)
                        return plugin_cls()

    @classmethod
    def register(cls, parents: type | tuple[type, ...], plugin):
        if not isinstance(parents, tuple):
            parents = (parents,)

        plugins = dict.fromkeys(parents, plugin)

        try:
            _plugins[cls].update(plugins)
        except KeyError:
            _plugins[cls] = plugins
        return plugin

    @classmethod
    def disassociate(cls, parents: type | tuple[type, ...]):

        if not isinstance(parents, tuple):
            parents = (parents,)

        deleted = {}

        for _cls in parents:
            try:
                deleted[_cls] = _plugins[cls].pop(_cls)
            except KeyError:
                deleted[_cls] = False

        return deleted


class ExistingModuleLoader(Loader):
    # Returns an existing module from the sys.module cache without loading a duplicate module

    def create_module(self, spec):
        return sys.modules[spec.name]

    def exec_module(self, module):
        pass


class PluginFinder(MetaPathFinder):

    import_paths = set()
    root_dir: Path = None
    search_dirs = []

    def __new__(cls, root_dir: str | Path, search_dirs: tuple[str, ...] | list[str, ...]):
        if isinstance(root_dir, str):
            root_dir = Path(root_dir)
        cls.root_dir = root_dir
        cls.search_dirs = search_dirs
        return cls

    @classmethod
    def find_spec(cls, name: str, path: Sequence[str], target=None):
        parent_name, _, child_name = name.rpartition('.')
        if path is None:
            return
        path = path[0]

        # Search for plugin directories
        plugins = []
        for _dir in cls.search_dirs:
            plugins.extend(find(path, contains=_dir, is_dir=True))

        # Import all modules from within plugin directory
        for _path in plugins:
            # Cache import path and break if already present to avoid an infinite loop through PluginFinder
            if _path in cls.import_paths:
                break
            cls.import_paths.add(_path)

            module_paths = find(_path, ext='.py', recursive=True)
            for module in module_paths:
                package = module.parent.as_posix()
                parts = module.parts
                root_dir = cls.root_dir.name
                index = parts.index(root_dir)
                if parts[-1] == '__init__.py':
                    continue
                full_name = '.'.join(parts[index:]).removesuffix('.py')
                try:
                    import_module(full_name, package)
                    logger.log(logging.DEBUG, f'{full_name} imported')

                # Ignore not found errors triggered during automatic import
                except ModuleNotFoundError as error:
                    logger.log(logging.DEBUG, f'Plugin module {full_name} could not be imported')
                    continue

        if name in sys.modules:
            # module has already been loaded during a previous import_module() call.
            # Pass module to ExistingObjLoader to return the existing module otherwise existing module will be
            # duplicated.
            spec = sys.modules[name].__spec__
            spec.loader = ExistingModuleLoader()
            return spec


def register(parents: type | str | tuple[type | str, ...], container: Type[PluginContainer]):

    if not isinstance(parents, tuple):
        parents = (parents,)

    def _register(plugin):
        # Check if plugin.__init__ accepts any arguments
        arg_spec = inspect.getfullargspec(plugin.__init__)
        if arg_spec.varargs is None and len(arg_spec.args) == 1:
            # Set flag if plugin is initialised without obj
            setattr(plugin, 'obj_init', False)
        else:
            # Set flag if plugin is initialised with obj
            setattr(plugin, 'obj_init', True)

        for _cls in parents:
            try:
                _plugins[container][_cls] = plugin
            except KeyError:
                _plugins[container] = {}
                _plugins[container][_cls] = plugin
        return plugin
    return _register


def direct_register(plugins: dict[type, type], container: Type[PluginContainer]):

    if container in _plugins:
        _plugins[container].update(plugins)
    else:
        _plugins[container] = plugins


def delete(container: Type[PluginContainer]):

    deleted = {}

    try:
        _container = _plugins.pop(container)
        for key in _container.keys():
            deleted.update(container.disassociate(key))

    except KeyError:
        pass

    return deleted


def get_plugins():
    return _plugins
