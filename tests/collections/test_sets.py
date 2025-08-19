from lowerhouse.collections.sets import OrderedSet, WeakCustomHashSet


class TestOrderedSet:

    def test_empty(self):
        assert isinstance(OrderedSet(), OrderedSet)

    def test_cast_to_list(self):
        assert isinstance(list(OrderedSet()), list)

    def test_init_with_tuple(self):
        _actual = 1, 3, 2, 3
        actual = OrderedSet(_actual)
        expected = 1, 3, 2
        assert tuple(actual) == expected

    def test_update(self):
        _actual = 1, 2, 3
        actual = OrderedSet(_actual)
        actual.update(2, 3, 4, 5)
        expected = 1, 2, 3, 4, 5
        assert tuple(actual) == expected

    def test_update_set_with_WeakCustomHashSet(self):
        class WeakObj:
            pass
        expected = {WeakObj()}
        weak_set = WeakCustomHashSet(expected)
        actual = set()
        actual.update(weak_set)
        assert actual == expected
