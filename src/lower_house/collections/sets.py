from __future__ import annotations

from collections import OrderedDict
from collections.abc import MutableSet
from typing import Callable, Iterable, TypeVar, Generic
from weakref import WeakValueDictionary
from ..helpers.dictionary import difference, intersect

T = TypeVar('T')


class OrderedSet(OrderedDict, MutableSet):

    def __init__(self, iterable=()):
        iterable = dict.fromkeys(iterable, None)
        super().__init__(iterable)

    def update(self, *args, **kwargs):
        if kwargs:
            raise TypeError("update() takes no keyword arguments")
        new_dict = dict.fromkeys(args, None)
        super().update(new_dict)

    def add(self, elem):
        self[elem] = None

    def discard(self, elem):
        self.pop(elem, None)

    def __le__(self, other):
        return all(e in other for e in self)

    def __lt__(self, other):
        return self <= other and self != other

    def __ge__(self, other):
        return all(e in self for e in other)

    def __gt__(self, other):
        return self >= other and self != other

    def __repr__(self):
        return 'OrderedSet([%s])' % (', '.join(map(repr, self.keys())))

    def __str__(self):
        return '{%s}' % (', '.join(map(repr, self.keys())))

    difference = property(lambda self: self.__sub__)
    difference_update = property(lambda self: self.__isub__)
    intersection = property(lambda self: self.__and__)
    intersection_update = property(lambda self: self.__iand__)
    issubset = property(lambda self: self.__le__)
    issuperset = property(lambda self: self.__ge__)
    symmetric_difference = property(lambda self: self.__xor__)
    symmetric_difference_update = property(lambda self: self.__ixor__)
    union = property(lambda self: self.__or__)


class _CustomHashSet(Generic[T]):

    def __init__(self, s: tuple | list | set = None, custom_hash: Callable = id, weak: bool = False):
        """
        Set type object implementing a custom hash rather than using the default obj.__hash__ magic method.

        :param s: iterable object
        :param custom_hash: custom hash method to be called on each object in iterable
        :param weak: Store values in WeakValueDictionary
        """

        self._hash = custom_hash
        if s is None:
            s = ()
        if weak:
            container = WeakValueDictionary
        else:
            container = dict
        self._container = container
        self._items = container(self._get_dict(s))
        super().__init__()

    def __repr__(self):
        return f'{list(self.values)}'

    def __eq__(self, other):
        return self._items == other

    def __iter__(self):
        return iter(self.values)

    def __contains__(self, element):
        return self._hash(element) in self._items

    def __len__(self):
        return len(self._items)

    def _get_dict(self, s: Iterable):
        return {self._hash(item): item for item, item in zip(s, s)}

    def pop(self):
        key = set(self._items.keys()).pop()
        return self._items.pop(key)

    def remove(self, element):
        self._items.pop(self._hash(element))

    def update(self, s: Iterable) -> None:
        self._items.update(self._get_dict(s))

    def add(self, element):
        if element not in self._items:
            self._items[self._hash(element)] = element

    def clear(self):
        self._items = self._container()

    def difference(self, s: Iterable):
        return set(difference((self._items, self._get_dict(s))).values())

    def intersection(self, s: Iterable):
        return set(intersect((self._items, self._get_dict(s))).values())

    @property
    def values(self):
        return self._items.values()


class CustomHashSet(_CustomHashSet):

    def __init__(self, s: Iterable = None, custom_hash: Callable = id):
        """
        Set type object implementing a custom hash rather than using the default obj.__hash__ magic method.

        :param s: iterable object
        :param custom_hash: custom hash method to be called on each object in iterable
        """
        super().__init__(s, custom_hash)


class WeakCustomHashSet(_CustomHashSet):

    def __init__(self, s: set = None, custom_hash: Callable = id):
        """
        WeakSet type object implementing a custom hash rather than using the default obj.__hash__ magic method.

        :param s: iterable object
        :param custom_hash: custom hash method to be called on each object in iterable
        """
        super().__init__(s, custom_hash, True)
