from lowerhouse.mixins.extendable import Extendable, ext_super, ext_setup, set_cls_arg_spec, ext_init


class ParentBase:

    def __init__(self):
        self.attribute = 'base attr'

    def base_method_for_super(self):
        self.attribute = 'base method super'


class Parent(ParentBase, Extendable):

    def __repr__(self):
        return 'Parent repr'

    def parent_method_for_override(self):
        self.attribute = 'parent method'

    def inherited_parent_method(self):
        pass

    def base_method_for_super(self):
        super().base_method_for_super()


class DifferentParent(ParentBase, Extendable):

    def __new__(cls, *args, **kwargs):
        return Parent()


class PreInitialisedParent(ParentBase, Extendable):

    singleton = None

    def __new__(cls, *args, **kwargs):
        if cls.singleton is None:
            cls.singleton = super().__new__(cls, *args, **kwargs)
        return cls.singleton

    def __init__(self):
        super().__init__()
        self.attribute = 'Re-initialised instance'


class SuperParent(Parent):

    def parent_method_for_override(self):
        self.attribute = 'parent super attr'


class TestSetAttr:

    def test_set_obj_method(self):
        def parent_method(obj: Parent):
            obj.attribute = 'test modified attr'
        parent = Parent()
        parent.parent_method_for_override = parent_method.__get__(parent)
        parent.parent_method_for_override()
        assert parent.attribute == 'test modified attr'


# noinspection PyArgumentList
class TestInit:

    def test_init_parent(self):
        parent = Parent()
        assert isinstance(parent, Parent)

    def test_init_different_class(self):
        parent = DifferentParent()
        assert isinstance(parent, Parent)

    def test_pre_initialised_class(self):
        pre_init = PreInitialisedParent()
        assert id(pre_init) == id(PreInitialisedParent())

    def test_extended_init(self):
        parent = Parent(extensions=ExtB)
        parent.__init__()
        assert parent.attribute == 'base attr'


class ExtWithInitMethod:

    @ext_init
    def init_method(self):
        pass


# noinspection PyArgumentList
class TestDecorators:

    def test_ext_init(self):
        parent = Parent(extensions=ExtWithInitMethod)
        assert not hasattr(parent, 'init_method')


# Test Basic Extension functions
class ExtA(Parent):

    def __init__(self):
        super().__init__()

    def __repr__(self):
        return 'ExtA repr'

    def parent_method_for_override(self):
        self.attribute = 'ExtA method'


class ExtB(Parent):

    def __init__(self):
        super().__init__()
        self.attribute = 'ExtB attr'


class ExtC(Parent):

    def parent_method_for_override(self):
        self.attribute = 'ExtC method'


class ExtD(SuperParent):

    def parent_method_for_override(self):
        ext_super(self)

    def base_method_for_super(self):
        self.attribute = 'ExtD method'
        super(SuperParent, self).base_method_for_super()


class ExtE(Parent):

    def __init__(self, parent):
        self.parent = parent
        super().__init__()


class ExtF(Parent):

    def __init__(self, value, parent=None):
        self.parent = parent
        self.value = value
        super().__init__()


class ExtG:

    def __init__(self, parent=None):
        self.name = None
        self.init_method(parent)

    @ext_init
    def init_method(self, parent):
        self.name = parent.__class__.__name__


# noinspection PyArgumentList
class TestAddBasicExtension:

    def test_parent_method(self):
        parent = Parent()
        parent.parent_method_for_override()
        assert parent.attribute == 'parent method'

    def test_extended_method_with_type(self):
        parent = Parent(extensions=ExtA)
        parent.parent_method_for_override()
        assert parent.attribute == 'ExtA method'

    def test_extended_method_location(self):
        parent = Parent(extensions=ExtA)
        assert 'parent_method_for_override' in parent.__dict__

    def test_extended_attribute_with_type(self):
        parent = Parent(extensions=ExtB)
        assert parent.attribute == 'ExtB attr'

    def test_inherited_method_fetched_from_extendable_class_dict(self):
        ext_parent = Parent(extensions=ExtA)
        assert 'inherited_parent_method' not in ext_parent.__dict__

    def test_extended_method_with_object(self):
        ext = ExtA()
        parent = Parent(extensions=ext)
        parent.parent_method_for_override()
        assert parent.attribute == 'ExtA method'

    def test_extended_attribute_with_object(self):
        ext = ExtB()
        parent = Parent(extensions=ext)
        assert parent.attribute == 'ExtB attr'

    def test_show_extended_magic_method_not_possible(self):
        parent = Parent(extensions=ExtA)
        assert repr(parent) == 'Parent repr'

    def test_super_method(self):
        # When calling super, must call super(Parent, self).method()
        parent = SuperParent(extensions=ExtD)
        parent.base_method_for_super()
        assert parent.attribute == 'base method super'

    def test_ext_super_method(self):
        parent = SuperParent(extensions=ExtD)
        parent.parent_method_for_override()
        assert parent.attribute == 'parent super attr'

    def test_set_parent_attribute(self):
        parent = Parent(extensions=ExtE)
        parent.parent_method_for_override()
        assert getattr(parent, 'parent') == parent

    def test_set_parent_attribute_with_extargs(self):
        extargs = None,
        parent = Parent(extensions=ExtF, extargs=extargs)
        parent.parent_method_for_override()
        assert getattr(parent, 'parent') == parent


# noinspection PyArgumentList
class TestAddMultipleExtensions:

    def test_extended_method(self):
        parent = Parent(extensions=(ExtA, ExtC))
        parent.parent_method_for_override()
        assert parent.attribute == 'ExtC method'

    def test_add_duplicate_ext(self):
        parent = Parent(extensions=(ExtA, ExtA))
        parent.parent_method_for_override()
        assert parent.attribute == 'ExtA method'

    def test_add_ext(self):
        parent = Parent(extensions=ExtB)
        parent.add_extensions(ExtA)
        assert parent.attribute == 'base attr'

    def test_clear_ext(self):
        parent = Parent(extensions=(ExtB, ExtA))
        parent.clear_extensions()
        assert parent.attribute == 'base attr'


# Test Extensions with Arg Spec
class ParentWithArgs(ParentBase, Extendable):

    def __init__(self, arg_1, arg_2):
        super().__init__()
        self.arg_1 = arg_1
        self.arg_2 = arg_2


class ExtWithArgDefault:

    def __init__(self, ext_arg_1='ext_arg_1_default'):
        self.ext_arg_1 = ext_arg_1


class ExtWithVarArgs:

    def __init__(self, *args):
        self.args = args


class ExtWithArg:

    def __init__(self, arg_1):
        self.arg_1 = 'ext_' + arg_1


class ExtWithVarKwargs:

    def __init__(self, **kwargs):
        self.kwargs = kwargs


class ExtWithKwOnlyArgs:
    def __init__(self, *args, arg_1='ext_arg_1_kw_default'):
        self.arg_1 = arg_1


# noinspection PyArgumentList
class TestAddExtensionWithArgSpec:

    def test_ext_with_args_from_parent(self):
        args = 'arg_1', 'arg_2'
        parent = ParentWithArgs(*args, extensions=ExtWithArg)
        assert parent.arg_1 == 'ext_arg_1'

    def test_ext_with_arg_defaults(self):
        parent = Parent(extensions=ExtWithArgDefault)
        assert getattr(parent, 'ext_arg_1') == 'ext_arg_1_default'

    def test_ext_with_kwonlyarg_defualts(self):
        parent = Parent(extensions=ExtWithKwOnlyArgs)
        assert getattr(parent, 'arg_1') == 'ext_arg_1_kw_default'

    def test_ext_with_varargs_from_extargs(self):
        # Varargs passed via 'extargs' tuple
        args = 'arg_1', 'arg_2'
        parent = Parent(extensions=ExtWithVarArgs, extargs=args)
        assert getattr(parent, 'args') == args

    def test_ext_with_varkw_from_extkw(self):
        # Varkw passed via 'extkw' dict
        kwargs = {'kwargs': 'ext_kwargs'}
        parent = Parent(extensions=ExtWithVarKwargs, extkw=kwargs)
        assert getattr(parent, 'kwargs') == kwargs


# noinspection PyArgumentList
class TestAddMultipleExtensionWithArgSpec:

    def test_ext_with_args_from_parent(self):
        args = 'arg_1', 'arg_2'
        parent = ParentWithArgs(*args, extensions=(ExtWithArg, ExtA))
        assert parent.arg_1 == 'ext_arg_1'

    def test_ext_with_arg_defaults(self):
        parent = Parent(extensions=(ExtWithArgDefault, ExtA))
        assert getattr(parent, 'ext_arg_1') == 'ext_arg_1_default'

    def test_ext_with_kwonlyarg_defualts(self):
        parent = Parent(extensions=(ExtWithKwOnlyArgs, ExtA))
        assert getattr(parent, 'arg_1') == 'ext_arg_1_kw_default'

    def test_ext_with_varargs_from_extargs(self):
        # Varargs passed via 'extargs' tuple
        args = 'arg_1', 'arg_2'
        parent = Parent(extensions=(ExtWithVarArgs, ExtA), extargs=args)
        assert getattr(parent, 'args') == args

    def test_ext_with_varkw_from_extkw(self):
        # Varkw passed via 'extkw' dict
        kwargs = {'kwargs': 'ext_kwargs'}
        parent = Parent(extensions=(ExtWithVarKwargs, ExtA), extkw=kwargs)
        assert getattr(parent, 'kwargs') == kwargs


# noinspection PyArgumentList
class TestRemoveExtension:

    def test_remove_ext_with_attribute(self):
        parent = Parent(extensions=ExtB)
        parent.remove_extensions(ExtB)
        assert parent.attribute == 'ExtB attr'

    def test_remove_ext_with_method(self):
        parent = Parent(extensions=ExtA)
        parent.remove_extensions(ExtA)
        parent.parent_method_for_override()
        assert parent.attribute == 'parent method'

    def test_remove_multiple_extensions(self):
        parent = Parent(extensions=(ExtB, ExtA, ExtC))
        parent.remove_extensions(ExtA, ExtB)
        parent.parent_method_for_override()
        assert parent.attribute == 'ExtC method'

    def test_clear_multiple_extensions(self):
        parent = Parent(extensions=(ExtB, ExtA, ExtC()))
        parent.clear_extensions()
        parent.parent_method_for_override()
        assert parent.attribute == 'parent method'

    def test_remove_non_ero_ext(self):
        parent = Parent(extensions=(ExtB, ExtA))
        parent.remove_extensions(ExtC)
        parent.parent_method_for_override()
        assert parent.attribute == 'ExtA method'


# Test Descriptors
class ParentWithNonDataDescriptor(Extendable):

    def __init__(self):
        self._descriptor = 'parent non data descriptor'

    def _descriptor_getter(self):
        return self._descriptor

    @property
    def descriptor(self):
        return self._descriptor_getter()


class ParentWithDataDescriptor(Extendable):

    def __init__(self):
        self._descriptor = 'parent data descriptor'

    def _descriptor_getter(self):
        return self._descriptor

    def _descriptor_setter(self, value):
        self._descriptor = value

    @property
    def descriptor(self):
        return self._descriptor_getter()

    @descriptor.setter
    def descriptor(self, value):
        self._descriptor_setter(value)


class ExtWithNonDataDescriptor:

    def __init__(self):
        self._ext_descriptor = 'ext non data descriptor'

    def _descriptor_getter(self):
        return self._ext_descriptor

    @property
    def descriptor(self):
        return self._descriptor_getter()


class ExtWithDataDescriptor:

    def __init__(self):
        self._ext_descriptor = 'ext data descriptor'

    def _descriptor_getter(self):
        return self._ext_descriptor

    def _descriptor_setter(self, value):
        self._ext_descriptor = value

    @property
    def descriptor(self):
        return self._descriptor_getter()

    @descriptor.setter
    def descriptor(self, value):
        self._descriptor_setter(value)


# noinspection PyArgumentList
class TestDescriptorExt:

    def test_non_data_descriptor_parent_and_ext(self):
        parent = ParentWithNonDataDescriptor(extensions=ExtWithNonDataDescriptor)
        assert getattr(parent, 'descriptor') == 'ext non data descriptor'

    def test_data_descriptor_parent_non_data_descriptor_ext(self):
        parent = ParentWithDataDescriptor(extensions=ExtWithNonDataDescriptor)
        assert getattr(parent, 'descriptor') == 'ext non data descriptor'


@set_cls_arg_spec
class ExtH:

    def __init__(self, attribute: str = 'ExtE'):
        self.attribute = attribute


class ExtI:

    def __init__(self, attribute: str = 'ExtF'):
        self.attribute = attribute


class TestExtensionSubclass:

    def test_ext_has_arg_spec_dict_attr(self):
        ext = ExtH()
        assert hasattr(ext, '__arg_spec_dict__')

    def test_ext_does_not_have_arg_spec_dict_attr(self):
        ext = ExtI()
        assert not hasattr(ext, '__arg_spec_dict__')

    def test_ext_E_value(self):
        ext = ExtH()
        assert getattr(ext, '__arg_spec_dict__') == {'attribute': 'ExtE'}


class Obj(Extendable):
    pass


@ext_setup(ExtA, ExtB, ExtC)
class ExtWithUniversalDependencies:
    pass


@ext_setup({Parent: (ExtA, ExtB, ExtC)})
class ExtWithRestrictiveDependencies:
    pass


# noinspection PyArgumentList
class TestExtDependencies:

    def test_ext_setup_new_cls_attr(self):
        assert hasattr(ExtWithUniversalDependencies, '__ext_dependencies__')

    def test_ext_setup_attr(self):
        assert getattr(ExtWithUniversalDependencies, '__ext_dependencies__') == {object: (ExtA, ExtB, ExtC)}

    def test_get_no_dependencies(self):
        parent = Parent()
        dependencies = parent.get_dependencies(ExtA, ExtC)
        assert len(dependencies) == 0

    def test_get_dependencies(self):
        parent = Parent()
        dependencies = parent.get_dependencies(ExtWithUniversalDependencies)
        assert dependencies == [ExtA, ExtB, ExtC]

    def test_get_installation_list_with_correct_parent(self):
        parent = Parent()
        installation_list = parent.get_installation_list(ExtWithRestrictiveDependencies)
        assert installation_list == [ExtWithRestrictiveDependencies, ExtA, ExtB, ExtC]

    def test_get_installation_list_with_different_parent(self):
        obj = Obj()
        installation_list = obj.get_installation_list(ExtWithRestrictiveDependencies)
        assert installation_list == [ExtWithRestrictiveDependencies, ]
