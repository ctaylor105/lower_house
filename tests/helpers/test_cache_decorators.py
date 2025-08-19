from lowerhouse.helpers.cache_decorators import cache_ojb_attr


class Example:

    @cache_ojb_attr('attr')
    def decorate_object(self, obj):
        return obj


class Obj:
    pass


class TestCacheDecorator:

    def test_decorate_self(self):
        example = Example()
        obj = Obj()
        example.decorate_object(obj)
        assert hasattr(example, 'attr')

    def test_decorate_self_with_obj(self):
        example = Example()
        obj = Obj()
        example.decorate_object(obj)
        assert getattr(example, 'attr') == obj

