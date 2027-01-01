import unittest

from canopen.objectdictionary import ODArray, ODRecord, ODVariable, ObjectDictionary


class TestNameIndex(unittest.TestCase):
    def test_replace_object(self):
        od = ObjectDictionary()
        od.add_object(ODVariable("old", 0x2000))
        od.add_object(ODVariable("new", 0x2000))
        self.assertNotIn("old", od)
        self.assertIs(od["new"], od[0x2000])

    def test_replace_member(self):
        for kind in (ODRecord, ODArray):
            group = kind("group", 0x2000)
            group.add_member(ODVariable("old", 0x2000, 1))
            group.add_member(ODVariable("new", 0x2000, 1))
            with self.assertRaises(KeyError):
                group["old"]
            self.assertIs(group["new"], group[1])

    def test_keep_name_reassigned_to_another_index(self):
        od = ObjectDictionary()
        od.add_object(ODVariable("shared", 0x2000))
        od.add_object(ODVariable("shared", 0x2001))
        od.add_object(ODVariable("new", 0x2000))
        self.assertIs(od["shared"], od[0x2001])
        self.assertIs(od["new"], od[0x2000])
