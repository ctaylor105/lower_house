from lowerhouse.collections.dictionary import CustomHashDict


class TestCustomHashDict:

    def test_init_empty(self):
        d = CustomHashDict()
        assert isinstance(d, CustomHashDict)

    def test_init(self):
        items = {1: 'a', 2: 'b', 3: 'c'}
        d = CustomHashDict(items)
        assert isinstance(d, CustomHashDict)

    def test_len(self):
        items = {1: 'a', 2: 'b', 3: 'c'}
        d = CustomHashDict(items)
        assert len(d) == 3

    def test_keys(self):
        items = {1: 'a', 2: 'b', 3: 'c'}
        d = CustomHashDict(items)
        assert tuple(d.keys()) == tuple(items.keys())

    def test_values(self):
        items = {1: 'a', 2: 'b', 3: 'c'}
        d = CustomHashDict(items)
        assert tuple(d.values()) == tuple(items.values())

    def test_items(self):
        items = {1: 'a', 2: 'b', 3: 'c'}
        d = CustomHashDict(items)
        assert tuple(d.items()) == tuple(items.items())

    def test_repr(self):
        items = {1: 'a', 2: 'b', 3: 'c'}
        d = CustomHashDict(items)
        assert repr(d) == repr(items)

    def test_str(self):
        items = {1: 'a', 2: 'b', 3: 'c'}
        d = CustomHashDict(items)
        assert str(d) == str(items)

    def test_equals(self):
        items_1 = {1: 'a', 2: 'b', 3: 'c'}
        items_2 = {3: 'c', 2: 'b', 1: 'a'}
        d_1 = CustomHashDict(items_1)
        d_2 = CustomHashDict(items_2)
        assert d_1 == d_2

    def test_equals_dict(self):
        items_1 = {1: 'a', 2: 'b', 3: 'c'}
        d_2 = {3: 'c', 2: 'b', 1: 'a'}
        d_1 = CustomHashDict(items_1)
        assert d_1 == d_2

    def test_get_item(self):
        items = {1: 'a', 2: 'b', 3: 'c'}
        d = CustomHashDict(items)
        assert d[1] == 'a'

    def test_set_item(self):
        items = {1: 'a', 2: 'b', 3: 'c'}
        d = CustomHashDict(items)
        d[1] = 'd'
        assert d[1] == 'd'

    def test_update_with_dict(self):
        items = {1: 'a', 2: 'b', 3: 'c'}
        new_items = {1: 'd', 2: 'e', 3: 'f', 4: 'g'}
        d = CustomHashDict(items)
        d.update(new_items)
        assert d == new_items

    def test_update_with_CustomHashDict(self):
        items = {1: 'a', 2: 'b', 3: 'c'}
        new_items = {1: 'd', 2: 'e', 3: 'f', 4: 'g'}
        d = CustomHashDict(items)
        n_d = CustomHashDict(new_items)
        d.update(n_d)
        assert d == new_items

    def test_update_dict_with_CustomHashDict(self):
        d = {1: 'a', 2: 'b', 3: 'c'}
        new_items = {1: 'd', 2: 'e', 3: 'f', 4: 'g'}
        n_d = CustomHashDict(new_items)
        d.update(n_d)
        assert d == new_items

    def test_pop_item(self):
        items = {1: 'a', 2: 'b', 3: 'c'}
        d = CustomHashDict(items)
        actual = d.pop(1)
        assert actual == 'a'

    def test_pop_len(self):
        items = {1: 'a', 2: 'b', 3: 'c'}
        d = CustomHashDict(items)
        d.pop(1)
        assert len(d) == 2
