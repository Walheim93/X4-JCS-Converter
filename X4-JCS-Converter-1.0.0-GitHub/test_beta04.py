import tempfile,unittest,hashlib
from unittest.mock import patch as mock
from pathlib import Path
import patch
from test_patch import fixture

class Update(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base=Path(tmp.name)
        self.mod=self.base/'ship_variation_expansion'
        self.mod.mkdir()
        (self.mod/'content.xml').write_text('<content id="demo" name="Ship Variation Expansion"/>')
        self.file=self.mod/'test.jcs'
        self.file.write_bytes(fixture())
        self.dest=self.build()
    def build(self,previous=None):
        return patch.run([self.mod],True,report=lambda s:None,replace=previous)
    def test_replace(self):
        self.assertEqual(self.dest.name,'ship_variation_expansion_patched')
        self.assertEqual(patch.metadata(self.dest)[0],self.dest.name)
        self.assertEqual(patch.discover(self.base),[self.mod])
        self.assertEqual(self.build(patch.existing([self.mod])),self.dest)
        patch.verify(self.dest)
    def test_old(self):
        old=self.base/('jcs9_'+hashlib.sha256(repr(['demo']).encode()).hexdigest()[:12])
        self.dest.rename(old)
        xml=old/'content.xml'
        xml.write_text(xml.read_text().replace(self.dest.name,old.name))
        self.assertEqual(patch.existing([self.mod]),old)
        self.build(old)
        self.assertFalse(old.exists())
        patch.verify(self.dest)
    def test_protect(self):
        other=self.dest/'keep.txt'
        other.write_text('keep')
        with self.assertRaises(ValueError): self.build(self.dest)
        self.assertEqual(other.read_text(),'keep')
    def test_failed_conversion(self):
        self.file.write_bytes(b'bad')
        with self.assertRaises(ValueError): self.build(self.dest)
        patch.verify(self.dest)
    def test_rollback(self):
        rename=Path.rename
        def fail(src,dst):
            if src.name==self.dest.name and src!=self.dest: raise OSError()
            return rename(src,dst)
        with mock.object(Path,'rename',fail),self.assertRaises(OSError):
            self.build(self.dest)
        patch.verify(self.dest)
    def test_multi(self):
        self.assertEqual(patch.target([self.base/'ror_part2',self.base/'ror']).name,'ror__ror_part2_patched')
