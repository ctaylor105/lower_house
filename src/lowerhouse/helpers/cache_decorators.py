from __future__ import annotations


def cache_ojb_attr(attr: str):
    """
    Caches the return value of a function in the first argument of the decorated function, or returns the original
    value if already cached.

    Typical usage is with a class method,

    :param attr: Cached attribute name
    :return: function value
    """

    def _cache_cls_attr(fn):
        def wrapper(obj, *args, **kwargs):
            # Check for attribute in obj and return if found
            if hasattr(obj, attr):
                return getattr(obj, attr)
            # Get attribute from fn and set as new attr in obj
            value = fn(obj, *args, **kwargs)
            setattr(obj, attr, value)
            return value
        return wrapper

    return _cache_cls_attr
