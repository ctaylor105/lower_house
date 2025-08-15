from __future__ import annotations

import weakref


class WeakList(list):

    def __init__(self, iterable = ()):
        super().__init__(weakref.ref(item) for item in iterable)

    def __setitem__(self, key, value):
        super().__setitem__(key, weakref.ref(value))

    def __iter__(self):
        for item in super().__iter__():  # type: weakref.ref
            yield item()

    def insert(self, index, item) -> None:
        super().insert(index, weakref.ref(item))

    def append(self, item) -> None:
        super().append(weakref.ref(item, self.remove))

    def extend(self, iterable) -> None:
        if isinstance(iterable, type(self)):
            super().extend(iterable)
        else:
            super().extend(weakref.ref(item) for item in iterable)
