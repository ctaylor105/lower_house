from __future__ import annotations
from types import MethodType


def decorate_methods(decorator):
    """
    Decorator function for __getattribute__ method.  Decorates all class methods with decorator when they are called.
    :param decorator: decorator function to be applied to all class methods.
    :return: None
    """
    def decorate_method(fn):
        def fn_wrapper(self, *args):
            obj = fn(self, *args)
            if isinstance(obj, MethodType):
                return decorator(self, obj)
            else:
                return obj
        return fn_wrapper
    return decorate_method


def class_decorator(decorator):
    def class_wrapper(cls):
        for name in cls.__dict__:
            attr = getattr(cls, name)
            if hasattr(attr, '__call__') and name != '__init__':
                setattr(cls, name, decorator(attr))
        return cls
    return class_wrapper
