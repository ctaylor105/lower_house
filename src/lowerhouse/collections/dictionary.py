from __future__ import annotations

from typing import Callable, TypeVar, Generic


T = TypeVar('T')


class CustomHashDict(Generic[T]):

    def __init__(self, d: dict = None, hash_key: Callable = id):
        """
        Dict type object implementing a custom hash rather than using the default obj.__hash__ magic method.

        :param d: dict object
        :param hash_key: custom hash method to be called on each object in iterable
        :param weak: Store values in WeakValueDictionary
        """
        self._hash = hash_key
        if d is None:
            d = {}
        self._keys = self._get_keys(d)
        self._values = self._get_values(d)
        super().__init__()

    def __repr__(self):
        s = []
        for key, value in self.items():
            _s = f'{key!r}: {value!r}'
            s.append(_s)
        _s = ', '
        s = _s.join(s)
        return '{' + s + '}'

    def __eq__(self, other: dict | CustomHashDict):
        return self._keys == self._get_keys(other)

    def __contains__(self, element):
        return self._hash(element) in self._keys

    def __len__(self):
        return len(self._keys)

    def __getitem__(self, item):
        key = self._hash(item)
        return self._values[key]

    def __setitem__(self, key, value):
        _key = self._hash(key)
        self._keys[_key] = key
        self._values[_key] = value

    def __iter__(self):
        return iter(self.keys())

    def _get_keys(self, d: dict):
        return {self._hash(key): value for key, value in zip(d, d)}

    def _get_values(self, d: dict):
        return {self._hash(key): value for key, value in zip(d, d.values())}

    def keys(self):
        return self._keys.values()

    def values(self):
        return self._values.values()

    def items(self):
        for key in self._keys.keys():
            yield self._keys[key], self._values[key]

    def pop(self, element):
        _key = self._hash(element)
        self._keys.pop(_key)
        return self._values.pop(_key)

    def update(self, d: dict | CustomHashDict) -> None:
        self._keys.update(self._get_keys(d))
        self._values.update(self._get_values(d))

    def clear(self):
        self._keys = {}
        self._values = {}
