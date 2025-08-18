import os

from lowerhouse.helpers.file_helpers import get_cls_file_path, get_cls_parent_path, find


class Example:
    pass


class TestGetClsFilePath:

    def test_cls(self):
        cls = Example
        actual = get_cls_file_path(cls)
        expected = os.path.dirname(__file__)
        assert actual.parent.as_posix() == expected

    def test_object(self):
        obj = Example()
        actual = get_cls_file_path(obj)
        expected = os.path.dirname(__file__)
        assert actual.parent.as_posix() == expected

    def test_get_parent(self):
        obj = Example()
        actual = get_cls_parent_path(obj)
        expected = os.path.dirname(__file__)
        assert actual.as_posix() == expected


class TestFindingFiles:

    def test_match_file(self):
        prefix = 'test'
        contains = 'file'
        ext = 'py'
        obj = Example()
        path = get_cls_parent_path(obj)
        files = find(path, prefix=prefix, contains=contains, ext=ext)
        assert contains in files[0].name
