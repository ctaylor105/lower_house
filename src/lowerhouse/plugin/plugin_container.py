from __future__ import annotations

import os.path
import sys
import inspect
import logging
from importlib import import_module
from importlib.abc import MetaPathFinder, Loader
from pathlib import Path
from typing import Type, Sequence

from lowerhouse.helpers.file_helpers import find, get_file_path

logger = logging.getLogger(__name__)
_plugins: dict[Type[PluginContainer], dict] = {}


class PluginImportError(ImportError):
    """A plugin module found by PluginFinder failed to import.

    Raised rather than skipped, so a broken plugin stops the program at start-up with its name and cause, instead of
    the features it registers quietly going missing.
    """

    def __init__(self, module: str, cause: BaseException):
        self.module = module
        self.cause = cause
        super().__init__(f'Plugin module {module} failed to import: {type(cause).__name__}: {cause}', name=module)


def _is_own_name(error: ModuleNotFoundError, full_name: str) -> bool:
    """True if the module that couldn't be found is full_name itself or one of its parent packages."""
    parts = full_name.split('.')
    return error.name in {'.'.join(parts[:i]) for i in range(1, len(parts) + 1)}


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
                        if plugin_cls.obj_init:  # Check obj_init flag set during register plugin
                            return plugin_cls(obj, *args, **kwargs)
                        return plugin_cls()
        return None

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

    def __new__(cls, root_dir: str | Path, search_dirs: tuple[str, ...] | list[str]):
        """
        Searches for and imports all plugin modules within the root directory from the provided search directories list.

        Import of plugin modules triggers the registration of those plugins with the relevant PluginContainer

        :param root_dir: search root path
        :param search_dirs: list of directory names to search for within the root directory
        """
        if isinstance(root_dir, str):
            root_dir = Path(root_dir)
        cls.root_dir = root_dir
        cls.search_dirs = search_dirs
        return cls

    @classmethod
    def find_spec(cls, name: str, path: Sequence[str], target=None):
        parent_name, _, child_name = name.rpartition('.')
        if path is None:
            return None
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

            # Find paths to files that match the search terms
            module_paths = find(_path, ext='.py', recursive=True)

            # For each file path, construct the module path in dot notation
            for module in module_paths:
                package = module.parent.as_posix()

                # Check module file is relative to cls.root_dir
                if not module.is_relative_to(cls.root_dir):
                    continue

                # Get the relative path from root_dir to module file
                parts = [cls.root_dir.name]
                parts.extend(module.relative_to(cls.root_dir).parts)

                # Ignore __init__.py modules
                if parts[-1] == '__init__.py':
                    continue

                # Construct module path in dot notation
                full_name = '.'.join(parts).removesuffix('.py')

                try:
                    import_module(full_name, package)
                    logger.log(logging.DEBUG, f'{full_name} imported')

                except ModuleNotFoundError as error:
                    # The finder builds module names from file paths. If that name (or a package above it) can't
                    # be found, the file isn't importable from root_dir: skip it, but say so. Anything else the
                    # plugin imports being missing is a broken plugin and is raised.
                    if _is_own_name(error, full_name):
                        logger.warning(f'Plugin module {full_name} skipped: {error}')
                        continue
                    raise PluginImportError(full_name, error) from error
                except Exception as error:
                    raise PluginImportError(full_name, error) from error

        if name in sys.modules:
            # module has already been loaded during a previous import_module() call.
            # Pass module to ExistingObjLoader to return the existing module otherwise existing module will be
            # duplicated.
            spec = sys.modules[name].__spec__
            spec.loader = ExistingModuleLoader()
            return spec
        return None


def find_plugins(search_dirs: tuple[str, ...] | list[str], steps=1, index=0):
    """
    Adds PluginFinder class to sys.meta_path based on a root directory relative to the calling module directory

    :param search_dirs: plugin search directories
    :param steps: steps back from current module on file path
    :param index: index to insert PluginFinder in sys.meta_path
    """
    f = list(sys._current_frames().values())[-1] # noqa
    module_dir = f.f_back.f_globals['__file__']
    root_dir = get_file_path(module_dir, '', steps)
    sys.meta_path.insert(index, PluginFinder(root_dir, search_dirs))


def register(parents: type | str | tuple[type | str, ...], container: Type[PluginContainer]):

    if not isinstance(parents, tuple):
        parents = (parents,)

    def _register(plugin):
        # Check if plugin.__init__ accepts any arguments
        arg_spec = inspect.getfullargspec(plugin.__init__)
        # A class without its own __init__ inherits object.__init__, whose (self, *args, **kwargs) signature would
        # otherwise read as "takes the object"; object() takes no arguments.
        if plugin.__init__ is object.__init__ or (arg_spec.varargs is None and len(arg_spec.args) == 1):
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
