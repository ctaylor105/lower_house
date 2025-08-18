from __future__ import annotations

import itertools
from inspect import getfullargspec, currentframe
from abc import ABCMeta
from types import FunctionType
from typing import Union, Iterable, Any, overload, OrderedDict, Type

from src.lowerhouse.helpers.cache_decorators import cache_ojb_attr
from src.lowerhouse.helpers.iterable import get_list
from src.lowerhouse.collections.sets import  OrderedSet
from src.lowerhouse.helpers.dictionary import intersect, subtract


def set_cls_arg_spec(cls: type):
    _get_arg_spec_dict(cls)
    return cls


# Use cache_obj_attr to limit calls to inspect
@cache_ojb_attr('__arg_spec_dict__')
def _get_arg_spec_dict(extension: type) -> OrderedDict:
    ext_arg_spec = getfullargspec(extension.__init__)

    # Get parameters from __init__ argspec
    args = ext_arg_spec.args

    # Remove self
    args.remove('self')

    # Create dict from positional parameters
    arg_spec_dict = OrderedDict.fromkeys(args)

    # Update arg_spec_dict with default positional parameters
    if ext_arg_spec.defaults is not None:
        defaults = reversed(ext_arg_spec.defaults)
        args = tuple(reversed(args))
        i = 0
        for default in defaults:
            arg_spec_dict[args[i]] = default

    # Update arg_spec_dict with kwonlydefaults
    if ext_arg_spec.kwonlydefaults is not None:
        arg_spec_dict.update(ext_arg_spec.kwonlydefaults)
    return arg_spec_dict


class Extension:
    """
    Optionally an extension may inherit from the Extension class which provides hooks that are called during the
    installation or removal of the extension
    """

    @staticmethod
    def add_hook(parent, ext: Type[Extension]):
        """
        Hook that will be called upon installation of an extension just prior to the extension being installed.
        Callable should return a True result upon successful execution of method.  An unsuccessful call to add_hook will
        prevent the installation of the extension.
        :return bool: True if add_hook is successful
        """
        return True

    @staticmethod
    def rm_hook(parent, ext: Type[Extension]):
        """
        Hook that will be called upon removal of an extension just prior to the extension being removed.
        Callable should return a True result upon successful execution of method.  An unsuccessful call to rm_hook will
        prevent the removal of the extension
        :return bool:  True if rm_hook is successful
        """
        return True


@overload
def ext_setup(*dependencies: type):
    pass


@overload
def ext_setup(dependencies: dict[type, tuple[type, ...] | list[type, ...]]):
    pass


def ext_setup(*args):
    """
    Class decorator to install Extension dependencies into the class attribute, __ext_dependencies__.

    Dependencies are of the form

    cls.__ext_dependencies__ = {DependentA: [DependencyA, DependencyB], DependentB: [DependencyC, ] ... etc.}

    Dependents are types for which one or more Dependencies should be installed in order to function correctly together
    with cls objects.

    This class decorator does nothing to install the given dependencies in the dependent object, this functionality is
    left to the user to call as and when necessary.

    :param args: Dict / list of dependencies
    :return: class decorator
    """
    dependencies = []
    if len(args) == 1 and isinstance(args[0], dict):
        dependencies = args[0]
    if len(args) > 1:
        dependencies = {object: args}

    def _ext_setup(cls):
        setattr(cls, '__ext_dependencies__', dependencies)
        return cls

    return _ext_setup


def ext_init(fn):
    """
    Decorator to denote methods that are to be used during the initialisation of the extension.  The parent
    object is not extended with these methods.

    :param fn: ext init only method
    :return: fn
    """
    setattr(fn, '__ext_init__', None)
    return fn


def cast_to_type(obj: Any):
    if not isinstance(obj, type):
        obj = type(obj)
    return obj


# noinspection SpellCheckingInspection
class _ExtMeta(type):

    keys = dict.fromkeys(('extensions', 'extargs', 'extkw'))

    def __call__(cls, *args, **kwargs):
        ext_dict = intersect((kwargs, cls.keys))
        kwargs = subtract(kwargs, cls.keys)

        return cls._get_ext_instance(cls, args, kwargs, **ext_dict)

    @classmethod
    def _get_ext_instance(mcs, cls, args, kwargs, extensions: Union[object, tuple[object, ...], ...] = None,
                          extargs=(), extkw: dict[str, object] = None):
        if extkw is None:
            extkw = {}

        # Construct a new object from the cls.__new__ method
        obj = cls.__new__(cls, *args, **kwargs)

        # Return the object if obj.__class__ != cls
        if not obj.__class__ == cls:
            return obj

        if isinstance(obj, Extendable):
            # Add earo and emro attributes to object if required during object __init__, i.e. if dependencies are to be
            # added during init.
            obj._earo = {}
            obj._emro = {}

        # Init object
        cls.__init__(obj, *args, **kwargs)

        if isinstance(obj, Extendable):
            # Add the parent class to the earo and emro
            obj._earo[cls] = set(obj.__dict__.keys())
            obj._emro[cls] = set()

            # Add extensions
            obj.add_extensions(extensions, extargs, extkw)
        return obj


class ExtMeta(_ExtMeta, ABCMeta):
    pass


# noinspection PyAttributeOutsideInit,SpellCheckingInspection
class Extendable(metaclass=ExtMeta):
    """
    Add hooks for extending an object's functionality.  Installated extension methods and attributes override those of
    the parent object, effectively subclassing the parent.

    The following attributes cannot be extended:
    -   Descriptors cannot be extended due to their position in the Python lookup chain and their position as class
        members.  A getter / setter method bound to the object instance is required as a hook to allow for extension of
        any descriptor.  Importantly, this applies to the builtin property descriptor.
    -   Extension attributes with the same name as Extandable descriptors will be ignored.
    -   To prevent issues with overwriting builtin methods such as __new__ and __init__, all methods with the '__*__'
        signature cannot be extended
    -   Magic / dunder methods cannot be extended as these are accessed directly by the interpreter.  As with
        descriptors a method hook called by the magic / dunder method may be extended.

    During initialisation of extensions, a dummy object will be created for each extension of class type from which the
    extension attributes are copied.

    The extendable object will automatically be passed to the extension __init__ if the argspec includes the
    arg / kw 'parent'.  Parent should only be used in the __init__ of the extension, thereafter, parent is self

    Extendable is inherited before other classes will try to call super on the following methods:
    -   __getstate__
    -   __setstate__

    When calling super in a method, the parent class must be used in the call otherwise an error is raised, i.e.:
        super(Parent, self).method(*args, **kwargs)
    This will 'skip' the original parent method.  To call 'super' on the original parent method, use the
    extendable.extsuper() method.

    Use of __init__ to re-initialise an object should be avoided if extensions also require re-initialisation.

    Use of __new__ on the extensions will not be applied to the Extendable instance.

    Optionally an extension may inherit from the Extension class which provides hooks that are called during the
    installation or removal of the extension.
    """

    def __getstate__(self):
        return self.getstate()

    # noinspection PyUnresolvedReferences
    def getstate(self):
        # Call super on __gegstate__ if implemented in __class__.mro()
        if hasattr(self.__class__, '__getstate__'):
            state = super().__getstate__()
        else:
            state = self.__dict__

        # Compile a list of extended attributes and methods in self.__dict__ and remove from state
        # Extensions will be re-initialised by __setstate__
        _state = set()
        for value in self._emro.values():
            _state.update(value)
        state = subtract(state, _state)
        return state

    def __setstate__(self, state):
        self.setstate(state)

    # noinspection PyUnresolvedReferences
    def setstate(self, state):
        # Call super on __setstate__ if implemented in __class__.mro()
        if hasattr(self.__class__, '__setstate__'):
            _state = super().__setstate__(state)
            if _state is not None:
                state = _state
        self.__dict__.update(state)

        # Manually clear old _earo & _emro and re-initialise all extensions
        exts = self.exts
        if len(exts) == 0:
            exts = None
        self._earo.clear()
        self._emro.clear()
        self.add_extensions(exts)

    def add_extensions(self, exts: Any | Iterable[Any], extargs=(), extkw: dict = None):
        """
        Adds single or iterable of extensions to the Extendable object.  Extargs and Extkw is passed only to the first
        extension in an iterable of extensions.

        Extargs is passed to the first extension as *extargs regardless of the presence of varargs argument

        :param exts:  Class to be used to extend Extenable object
        :param extargs:  Argspec varargs; passed to first extension only
        :param extkw:  Argspec varkw; passed to first extension only
        :return: None
        """
        if exts is not None:
            exts = get_list(exts)
            # Get a list of extension dependencies
            exts = self.get_installation_list(*exts)
            # Compile set of exts to prevent repeated installation of extensions
            exts = OrderedSet(exts)
            exts = self._run_add_hooks(exts)
            if len(exts) > 0:
                self._earo = self._add_ext_attrs(exts, extargs, extkw)
                self._emro = self._set_ext_methods(exts)

    # noinspection SpellCheckingInspection
    def get_installation_list(self, *exts: Any | Iterable[Any]):
        return self._get_installation_list(exts, get_full_list=True)

    # noinspection SpellCheckingInspection
    def get_dependencies(self, *exts: Any | Iterable[Any]):
        return self._get_installation_list(exts, get_full_list=False)

    # noinspection SpellCheckingInspection
    def _get_installation_list(self, exts: Iterable[Any], get_full_list=False):
        """
        Retrieves a list of extension dependencies.

        :param exts: Any object to be used as extension
        :return: List of extension dependencies
        """
        dependencies = []
        exts = get_list(exts)
        # Cycle through extensions and check dependencies
        for ext in exts:
            if get_full_list:
                dependencies.append(ext)
            ext_depenencies: dict[type, ..., tuple[type] | list[type]] = getattr(ext, '__ext_dependencies__', None)
            if ext_depenencies is None:
                continue
            for cls, _dependencies in ext_depenencies.items():
                if isinstance(self, cls):
                    # Check for sub-dependencies
                    dependencies.extend(self._get_installation_list(_dependencies, get_full_list=True))
        return list(OrderedSet(dependencies))

    def _run_add_hooks(self, exts: Iterable[Any]):
        # Check and run Extension.add_hooks before installing the extension.
        _exts = []
        for ext in exts:
            # Convert ext to type
            _ext = cast_to_type(ext)
            # Check for subclass of Extension and run Extension.add_hook
            if issubclass(_ext, Extension) and self._add_hook(_ext):
                _exts.append(ext)
            else:
                _exts.append(ext)
        return _exts

    def _add_hook(self, ext: type):
        return getattr(ext, 'add_hook')(self, ext)

    def _add_ext_attrs(self, extensions=(), extargs=(), extkw: dict = None):
        if extkw is None:
            extkw = {}
        attr_ero: dict[type, set[str]] = self._earo
        # Get existing extension types:
        extensions = *self._earo.keys(), *extensions

        # Cycle through list of extensions
        start_index = len(self._earo)
        for ext in extensions:
            if ext not in self._earo:
                # If arg is a type object, initialise with parent dict
                if isinstance(ext, type):
                    # Note:  In Pycharm if Cython debugging is enabled, and breakpoint is set to below line (omitting
                    # any others), this will cause the CPython interpreter to crash.  Disable Cython debugging with
                    # PYDEVD_USE_CYTHON=NO environment variable in run configuration.

                    # Only pass extargs & extkw to the first ext in the add_extensions tuple
                    if extensions.index(ext) == start_index:
                        arg_spec_dict = self._get_arg_spec(ext, extkw, extargs)
                        obj = ext(*extargs, **arg_spec_dict)
                    else:
                        arg_spec_dict = self._get_arg_spec(ext)
                        obj = ext(**arg_spec_dict)

                    # Get the extensions __dict__ attributes
                    attr = self._get_ext_attr(obj)
                # Otherwise use provided object as extension
                else:
                    attr = self._get_ext_attr(ext)

                # Set attributes and save to _earo dict
                self._set_attrs(attr)

                # Cast to type for storage in earo
                _ext = cast_to_type(ext)
                attr_ero[_ext] = set(attr.keys())
        return attr_ero

    def _get_arg_spec(self, extension: type, extkw=None, extargs=()):
        arg_spec_dict = _get_arg_spec_dict(extension)

        # Check for parent
        parent = False
        if 'parent' in arg_spec_dict:
            parent = True

        # Remove provided extargs from arg_spec_dict
        arg_spec_dict = list(arg_spec_dict.items())
        arg_spec_dict = dict(arg_spec_dict[len(extargs):])

        # Update a copy of self.__dict__ with value of any properties
        arg_spec = self.__dict__.copy()
        for key in arg_spec_dict.keys():
            if hasattr(self, key):
                arg_spec[key] = getattr(self, key)

        # Intersect self.__dict__ with arg_spec_dict
        arg_spec = intersect((arg_spec, arg_spec_dict))

        # Union of extkw with arg_spec if varkw is contained in arg_spec
        if extkw is not None and len(extkw) != 0:
            arg_spec = extkw | arg_spec

        # If parent in arg_spec, assign to self
        if parent:
            arg_spec['parent'] = self

        return arg_spec

    @staticmethod
    def _get_ext_attr(obj: object):
        attr = obj.__dict__

        # Remove extension attribute dicts from attr dict
        if isinstance(obj, Extendable):
            attr.pop('_earo')
            attr.pop('_emro')

        # Check for properties in ext with the same name as existing properties in cls
        for key, value in attr.items():
            if hasattr(obj.__class__, key):
                attr.pop(key)
        return attr

    def _set_attrs(self, attributes: dict[str, object]):
        for key, value in attributes.items():
            setattr(self, key, value)

    def _set_ext_methods(self, extensions = ()):
        method_ero: dict[type, set[str]] = self._emro
        # Get existing extension types:
        extensions = *self._emro.keys(), *extensions

        # Cycle through list of extensions
        for ext in extensions:
            if ext not in self._emro:
                # If arg is a type object, initialise with parent dict
                if isinstance(ext, type):
                    # Note:  In Pycharm if Cython debugging is enabled, and breakpoint is set to below line (omitting
                    # any others), this will cause the CPython interpreter to crash.  Disable Cython debugging with
                    # PYDEVD_USE_CYTHON=NO environment variable in run configuration.
                    methods = self._get_ext_methods(ext)
                # Otherwise use provided object as extension
                else:
                    methods = self._get_ext_methods(ext.__class__)
                self._set_methods(methods)

                # Cast ext to type for storage in emro
                _ext = cast_to_type(ext)
                method_ero[_ext] = set(methods.keys())
        return method_ero

    @classmethod
    def _get_ext_methods(cls, extension: type):
        methods = {}
        for _cls in extension.mro():
            # Prevent cycling through mro once the parent class is reached
            if _cls is cls:
                break
            for key, value in _cls.__dict__.items():
                # Don't overwrite with inherited methods
                if key in methods:
                    continue
                # Check for magic / dunder methods
                if key[:2] == '__' and key[-2:] == '__':
                    continue
                # Check for ext_init methods
                if hasattr(value, '__ext_init__'):
                    continue
                elif isinstance(value, property) and not hasattr(cls, key):
                    methods[key] = value
                elif isinstance(value, FunctionType):
                    methods[key] = value
        return methods

    def _set_methods(self, methods: dict[str, FunctionType]):
        for key, value in methods.items():
            try:  # Don't set attributes that cannot be set
                # Check if the method is new to the class
                if not hasattr(self.__class__, key):
                    setattr(self, key, value.__get__(self))
                # Else check if the method is the same as the parent method
                elif not getattr(self.__class__, key) == value:
                    setattr(self, key, value.__get__(self))
            except AttributeError:
                pass

    def clear_extensions(self):
        self.remove_extensions(*self.exts)

    def remove_extensions(self, *extensions: type):
        """
        Removes a given extension.
        All overwritten attributes retain their value.

        :param extensions: Extension type
        """
        for ext in extensions:
            # Cast to type before attempting removal of extension
            _ext = cast_to_type(ext)
            if issubclass(_ext, Extension) and not self._rm_hook(_ext):
                continue
            self._rm_ext(_ext)

    def _rm_hook(self, ext: type):
        return getattr(ext, 'rm_hook')(self, ext)

    def _rm_ext(self, ext):
        self._rm_ext_attr(ext)
        self._rm_ext_methods(ext)

    def _rm_ext_attr(self, ext):
        if ext in self._earo:
            self._rm_attrs(self._earo, ext)
            self._earo = self._add_ext_attrs()

    def _rm_ext_methods(self, ext):
        if ext in self._emro:
            self._rm_attrs(self._emro, ext)
            self._emro = self._set_ext_methods()

    def _rm_attrs(self, ero: dict[type, set[str]], ext):
        # Compile set of attributes popped from earo and emro
        arg_attrs = set()
        arg_attrs.update(ero.pop(ext))

        # Compile set of attributes that are not contained in any remaining extensions
        ext_attrs = set(itertools.chain(*ero.values()))
        attr_diff = arg_attrs.difference(ext_attrs)

        # Delete attributes that are not contained in any remaining extensions
        for attr in attr_diff:
            delattr(self, attr)

    @property
    def exts(self):
        exts = {*self._earo.keys(), *self._emro.keys()}
        exts.remove(self.__class__)
        return exts


def has_ext(obj, ext: type):
    return isinstance(obj, Extendable) and ext in obj.exts


def has_ext_superclass(obj, superclass: type):
    if isinstance(obj, Extendable):
        for _ext in obj.exts:
            if issubclass(_ext, superclass):
                return True
    return False


def ext_super(obj):
    name = currentframe().f_back.f_code.co_name
    method = getattr(obj.__class__, name)
    if isinstance(method, FunctionType):
        return method.__get__(obj)()
