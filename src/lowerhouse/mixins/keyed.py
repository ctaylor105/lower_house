"""One instance per key within a scope: a keyed cache that an owner object holds.

A ``Singleton`` is one instance per class for the whole program. Some objects are "one per value, within one
owner": one node per position within one structure, for example. An owner holds a ``KeyedCache``; asking it for an
instance with a key that is already present returns the existing instance, so two requests for the same key always
get the same object. Separate owners have separate caches, so nothing is shared between them.
"""
from __future__ import annotations

import weakref
from collections.abc import Callable, Hashable, Iterator
from typing import Generic, TypeVar


class Keyed:
    """Mixin for objects a ``KeyedCache`` can hold: ``cache_key()`` says which instances count as the same one."""

    def cache_key(self) -> Hashable:
        raise NotImplementedError(f'{type(self).__name__} must define cache_key()')


T = TypeVar('T')


class KeyedCache(Generic[T]):
    """Holds one instance per key.

    :param weak: hold instances by weak reference, so an instance nothing else uses drops out of the cache.
    """

    def __init__(self, weak: bool = False):
        self.weak = weak
        self._instances: dict[Hashable, T] | weakref.WeakValueDictionary = \
            weakref.WeakValueDictionary() if weak else {}

    def __len__(self) -> int:
        return len(self._instances)

    def __iter__(self) -> Iterator[T]:
        return iter(list(self._instances.values()))

    def __contains__(self, key: Hashable) -> bool:
        return key in self._instances

    def __repr__(self) -> str:
        return f'{type(self).__name__}({len(self)} instances)'

    def get(self, key: Hashable, default: T | None = None) -> T | None:
        """The instance held for key, or default."""
        return self._instances.get(key, default)

    def get_or_create(self, key: Hashable, factory: Callable[[], T]) -> T:
        """The instance held for key; if there is none, factory() is called once and its result held for key."""
        obj = self._instances.get(key)
        if obj is None:
            obj = factory()
            self._instances[key] = obj
        return obj

    def intern(self, obj: Keyed | T) -> T:
        """The held instance with obj's cache_key(); obj itself (now held) if there is none yet."""
        return self.get_or_create(obj.cache_key(), lambda: obj)

    def remove(self, key: Hashable) -> T | None:
        """Stop holding the instance for key; returns it, or None if there was none."""
        return self._instances.pop(key, None)

    def clear(self) -> None:
        self._instances.clear()
