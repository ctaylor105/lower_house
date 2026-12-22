import gc

import pytest

from lowerhouse.mixins.keyed import Keyed, KeyedCache


class Point(Keyed):
    """Two points count as the same when their coordinates round to the same value."""

    def __init__(self, x: float, y: float):
        self.x, self.y = x, y

    def cache_key(self):
        return round(self.x, 6), round(self.y, 6)


def test_get_or_create_returns_one_instance_per_key():
    cache = KeyedCache()
    calls = []
    a = cache.get_or_create('k', lambda: calls.append(1) or object())
    b = cache.get_or_create('k', lambda: calls.append(1) or object())
    assert a is b and calls == [1] and len(cache) == 1


def test_intern_returns_the_held_instance():
    cache = KeyedCache()
    first = cache.intern(Point(1.0, 2.0))
    second = cache.intern(Point(1.0 + 1e-9, 2.0))      # same key after rounding
    third = cache.intern(Point(3.0, 2.0))
    assert second is first and third is not first and len(cache) == 2


def test_separate_caches_share_nothing():
    a, b = KeyedCache(), KeyedCache()
    assert a.intern(Point(0, 0)) is not b.intern(Point(0, 0))


def test_get_contains_iter_remove_clear():
    cache = KeyedCache()
    p = cache.intern(Point(1, 1))
    assert (1, 1) in cache and cache.get((1, 1)) is p and cache.get('missing') is None
    assert list(cache) == [p]
    assert cache.remove((1, 1)) is p and (1, 1) not in cache and cache.remove((1, 1)) is None
    cache.intern(Point(2, 2))
    cache.clear()
    assert len(cache) == 0


def test_weak_cache_drops_unused_instances():
    cache = KeyedCache(weak=True)
    p = cache.intern(Point(1, 1))
    assert len(cache) == 1
    del p
    gc.collect()
    assert len(cache) == 0


def test_keyed_without_cache_key_says_so():
    with pytest.raises(NotImplementedError, match='cache_key'):
        KeyedCache().intern(Keyed())
