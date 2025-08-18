from __future__ import annotations

from functools import reduce


def intersect(dict_list):
    """
    Intersects an arbitrary number of dictionaries.  Values are prioritised from left to right.
    :param dict_list: list of dictionaries to be intersected
    :return:  dict
    """
    return reduce(lambda a, b: {x: a[x] for x in a.keys() & b.keys()}, dict_list)


def difference(dict_list):
    """
    Calculates the difference of an arbitrary number of dictionaries.
    :param dict_list: list of dictionaries to be differenced
    :return:  dict
    """
    return reduce(lambda a, b:
                  {x: a[x] for x in a.keys() - b.keys()} | {x: b[x] for x in b.keys() - a.keys()},
                  dict_list)


def subtract(a: dict, b: set | dict):
    """
    Subtracts the set / dict (b) from dict (a).  Keys that are in (b) but not in (a) are discarded

    :param a:  Minuend dict
    :param b: Subtrahend set / dict
    :return: dict
    """
    if isinstance(b, dict):
        return {x: a[x] for x in a.keys() - b.keys()}
    elif isinstance(b, set):
        return {x: a[x] for x in a.keys() - b}


def get(a: set, key):
    """
    Returns the element of a set corresponding to the key
    :param a: Set containing element
    :param key: Hash key of element
    :return: Element
    """
    d = dict(zip(a, a))
    return d[key]
