import numpy as np


def sigfig(x, n=10):
    _x = np.format_float_positional(x, precision=n, unique=False, fractional=False, trim='-')
    if '.' in _x:
        return float(_x)
    return int(_x)
