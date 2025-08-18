import copy


class Copyable:
    """
    Copyable mixin class to manage nested object references, specifically those with nested references to a parent
    object.

    Parent objects will be copied, but references

    Adds pre copy and post copy methods to be inherited
    """

    @staticmethod
    def empty_copy(obj):
        class Empty:
            pass

        new = Empty()
        new.__class__ = obj.__class__
        return new

    @staticmethod
    def pre_copy(obj_dict: dict, method: int):
        """
        Pre-copy hook to modify obj_dict as required before copy takes place
        :param obj_dict: obj.__dict__
        :param method: 0 - copy, 1 - deepcopy
        :return: modified obj.__dict__ copy
        """
        return obj_dict

    @staticmethod
    def post_copy(obj, method: int):  # pragma: no cover
        """
        Post-copy hook to modify expr as required before returning object
        :param obj: copied object
        :param method: 0 - copy, 1 - deepcopy
        :return: modified object
        """
        return obj

    def _copy(self, method: int, memodict: dict = None):
        """
        Creates a copy of the object according to copy or deepcopy method
        :param method: 0 - copy, 1 - deepcopy
        :return: Copy of object
        """
        if memodict is None:
            memodict = {}

        # Copy object __dict__
        obj_dict = self.__dict__.copy()

        # Create new object (using empty copy)
        obj = self.empty_copy(self)

        # Add self to the memodict to replace references to self with references to the new object
        memodict[id(self)] = obj

        # Run pre-copy hook on __dict__ copy to modify as required
        obj_dict = self.pre_copy(obj_dict, method)

        # Run copy method on dict and copy into empty object
        if method:
            obj_dict = copy.deepcopy(obj_dict, memodict)

        # Update new object with copied dict
        obj.__dict__ = obj_dict

        # Run any post copy methods
        obj = self.post_copy(obj, method)
        return obj

    def copy(self):
        return self._copy(0)

    def deepcopy(self):
        return self._copy(1)

    def __copy__(self):
        return self._copy(0)

    def __deepcopy__(self, memodict=None):
        return self._copy(1, memodict)
