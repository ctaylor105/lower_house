from __future__ import annotations

import logging
from abc import ABC, ABCMeta
from typing import Type
from .extendable import ExtMeta


class Singleton(ABC):

    """
    Class to be inherited by any Cached types that are a Singleton.

    Provides faster comparison methods between other Cached types.

    Prevents new object instances being created by copy and deepcopy.
    """

    def __eq__(self, other):
        # Check for identical objects
        if self is other:
            return True
        else:
            # Test if hash value is equal
            return super().__eq__(other)

    def __ne__(self, other):
        # Check for identical objects
        if self is not other:
            return True
        else:
            # Test if hash value is equal
            return super().__ne__(other)

    def __hash__(self):
        return super().__hash__()

    def __copy__(self):
        return self

    def __deepcopy__(self, memodict=None):
        return self


class _Cached(ExtMeta):
    """
    Caches and returns pre-initialised instances.  Primarily for use with Singletons, however can be used to return an
    existing instance of cls from cls.__new__ without calling cls.__init__.  Cached.get_singleton_cls must be called
    within cls.__new__ in order to request the singleton instance.

    New instances that are not an instance of cls will be returned before initialisation.  In this case it is assumed
    that the objects __new__ method returns a different object class that has already been initialised.

    To be used as the metaclass of any class that should return a Singleton for a given set of arguments,

    i.e. Number(1) -> One()
    """

    instances: dict[type, object] = {}
    cache_map: dict[type, dict[object, type]] = {}

    def __call__(cls: Type[_Cached], *args, **kwargs):
        # Check if first arg is mapped to a Cached class, i.e. Number(1) -> One()
        if not issubclass(cls, Singleton):
            return _Cached.get_cache_map_instance(cls, *args, **kwargs)
        return _Cached.get_singleton(cls, *args, **kwargs)

    @classmethod
    def get_cache_map_instance(mcs, cls, *args, **kwargs):
        # Get a new instance of the cls
        obj = cls.__new__(cls, *args, **kwargs)
        # Return the object if obj.__class__ != cls
        if not obj.__class__ == cls:
            return obj
        # Check if object has been initialised
        if hasattr(obj, '_initialised'):
            return obj
        # Initialise empty instance and return
        cls.__init__(obj, *args, **kwargs)
        obj._initialised = True
        return obj

    @classmethod
    def get_singleton(mcs, cls, *args, **kwargs):
        if cls not in mcs.instances:
            # Call ExtMeta to create new object
            obj = super().__call__(cls, *args, **kwargs)
            cls.__init__(obj, *args, **kwargs)
            obj._initialised = True
            mcs.instances[cls] = obj
        return mcs.instances[cls]

    @classmethod
    def cache_singleton(mcs, cls, key, value):
        try:
            mcs.cache_map[cls][key] = value
        except KeyError:
            mcs.cache_map[cls] = {}
            mcs.cache_map[cls][key] = value

    @classmethod
    def get_singleton_cls(mcs, cls, key):
        return mcs.cache_map[cls][key]


class Cached(_Cached, ABCMeta):
    """
    Cashes and returns singleton instances
    """
    pass


def exmap(cls, *keys):
    """
    Class decorator that creates a mapping between the given key and the given Singleton class.

    i.e. cache(Number, 1) -> {Number: {-1: NegOne, 0: Zero, 1: One}}

    :param cls: Cached class associated with returned value
    :param keys: keys to be associated with
    :return:
    """
    def _exmap(_cls):
        try:
            assert issubclass(_cls, Singleton)
            for key in keys:
                Cached.cache_singleton(cls, key, _cls)
        except AssertionError:
            logger = logging.getLogger(__name__)
            name = _cls.__name__
            s = f'Class {name} is not a subclass of Singleton.  Cache mapping between {keys} and {name} not created'
            logger.warning(s)
        return _cls
    return _exmap
