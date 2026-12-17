import unittest
from test_patch import box
from jcs import convert

class ShortBox(unittest.TestCase):
    def test_box(self):
        self.assertEqual(convert(box(True)),box(False))
    def test_invalid(self):
        b=box(True)
        for data in (b[:-1],b+b'x',b[:-1]+b'x',box(False),bytes(53),b[:33]+b'x'+b[34:]):
            with self.assertRaises(ValueError): convert(data)
