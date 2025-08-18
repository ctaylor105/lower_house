from __future__ import annotations

from typing import Union, Iterable


def _extend(*args, iterable: Union[list, tuple] = ()) -> list:
    iterable = list(iterable)
    for arg in args:
        if isinstance(arg, Iterable):
            iterable.extend(arg)
        else:
            iterable.append(arg)
    return iterable


def extend(fn):
    def wrapper(*args, **kwargs):
        value = fn(*args, **kwargs)
        if isinstance(value, Iterable):
            return _extend(*value)
        else:
            return _extend(value)
    return wrapper


def convert_str_to_tuple(*args):
    list_from_string = []
    list_append = list_from_string.append
    list_extend = list_from_string.extend
    # Convert args into tuple
    for entry in args:
        if type(entry) is str:
            split_list = entry.split(',')
            for value in split_list:
                value = value.strip()
                list_append(value)
        if type(entry) is list:
            list_extend(entry)
        if type(entry) is tuple:
            list_extend(entry)

    return tuple(list_from_string)


def get_tuple(obj) -> Iterable:
    if not isinstance(obj, Iterable):
        obj = tuple(obj)
    if not isinstance(obj, tuple):
        obj = tuple(obj)
    return obj

def get_list(obj) -> Iterable:
    if not isinstance(obj, Iterable):
        obj = list(obj)
    if not isinstance(obj, list):
        obj = list(obj)
    return obj
