"""Small synthetic fixtures only. Run with python -m unittest from this folder."""
import unittest,tempfile
from struct import pack
from pathlib import Path
import patch

def box(old):
    count='Q' if old else 'I'
    return pack('<IIBI5f'+count*2+'I',0,1,0,0,1000,1,1,1,.05,0,1,0xffffffff)

def fixture(old=True):
    count='Q' if old else 'I'
    return pack('<IIBI7f'+count,0,9,0,0,0,0,0,0,0,0,1,1)+box(old)+pack('<'+count,0)

class Tests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base=Path(temp.name)
        self.mod=self.base/'example'
        self.mod.mkdir()
        (self.mod/'content.xml').write_text('<content id="demo" name="Demo"/>')
        self.file=self.mod/'box-hull.jcs'
        self.file.write_bytes(fixture())
    def build(self,install=True,exclude=''):
        return patch.run([self.mod],install,exclude,report=lambda s:None)
    def test_loose(self):
        self.assertEqual(patch.discover(self.base),[self.mod])
        self.assertFalse(self.build(False).exists())
        dest=self.build()
        self.assertEqual((dest/'subst_01.dat').read_bytes(),fixture(False))
        self.assertEqual(self.file.read_bytes(),fixture())
        self.assertRaises(ValueError,self.build)
    def test_reject(self):
        for b in (fixture(False),fixture()[:-1],bytes(300),b''):
            self.file.write_bytes(b)
            self.assertRaises(ValueError,self.build)
            self.assertEqual(list(self.base.iterdir()),[self.mod])
    def test_exclude(self):
        (self.mod/'broken.jcs').write_bytes(b'bad')
        self.assertRaises(ValueError,self.build)
        self.assertTrue(self.build(exclude='BROKEN').exists())
    def test_catalog(self):
        data=fixture()
        cat=self.mod/'ext_01.cat'
        dat=self.mod/'ext_01.dat'
        cat.write_text(f'other.txt 1 1 {patch.digest(b"x")}\nbox-hull.jcs {len(data)} 1 {patch.digest(data)}\n')
        dat.write_bytes(b'x'+data)
        self.assertRaises(ValueError,self.build)
        self.file.unlink()
        dat.write_bytes(b'x'+bytes(len(data)))
        self.assertRaises(ValueError,self.build)
        dat.write_bytes(data)
        self.assertRaises(ValueError,self.build)
        dat.write_bytes(b'x'+data)
        self.assertTrue(self.build().exists())
