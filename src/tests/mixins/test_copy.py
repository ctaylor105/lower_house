from __future__ import annotations

import copy

from lowerhouse.mixins.copy import Copyable


class CircularRefObj(Copyable):

    def __init__(self, name: str = None, parent: CircularRefObj = None, child: CircularRefObj = None, depth: int = 0):
        self.name = name
        self.parent = parent
        self.child = child
        self.depth = depth
        self.create_child()
        self.assign_parent()
        self.assign_child()

    def __repr__(self):
        if self.name is None:
            return f'{id(self)}'
        return f'{self.name} - {id(self)}'

    def create_child(self):
        if self.depth != 0:
            self.child = CircularRefObj(depth=self.depth - 1)

    def assign_parent(self):
        if isinstance(self.child, CircularRefObj):
            self.child.parent = self

    def assign_child(self):
        if isinstance(self.parent, CircularRefObj):
            self.parent.child = self


class TestCopyable:

    def test_copy_child(self):
        A = CircularRefObj('A')
        B = CircularRefObj('B', A)
        actual = copy.deepcopy(A).child
        assert actual is not B

    def test_copy_parent(self):
        A = CircularRefObj('A')
        B = CircularRefObj('B', A)
        actual = copy.deepcopy(B).parent
        assert actual is not A

    def test_copy_parent_child(self):
        A = CircularRefObj('A')
        B = CircularRefObj('B', A)
        expected = copy.deepcopy(B)
        actual = expected.parent.child
        assert actual is expected

    def test_create_child(self):
        A = CircularRefObj(depth=2)
        assert A.child.child is not None

    def test_recreate_graph_via_copy(self):
        A = CircularRefObj(depth=2)
        child = copy.deepcopy(A.child)
        assert child.parent.child is child
