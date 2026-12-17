import unittest,tempfile
from pathlib import Path
import vrofix,patch,hashlib
from unittest.mock import patch as mock

class VroTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base=Path(tmp.name)/'extensions'
        self.base.mkdir()
        for folder,key,version in [('ror',vrofix.repairs.ROR,230),('ror_vro',vrofix.OLD,233),('vro',vrofix.VRO,502)]:
            p=self.base/folder
            p.mkdir()
            (p/'content.xml').write_text(f'<content id="{key}" version="{version}"/>')
        self.old=self.base/'ror_vro'
        self.mod=self.base/'ror'
        self.xml={vrofix.PATH+'units/size_xl/macros/ror_valkyrie_mk1_macro.xml':b'<diff><replace sel="/a/@b">20</replace><add sel="/a"><connection name="con_ishield_01"/></add></diff>',
                  'libraries/wares.xml':b'<diff><add sel="/wares"><ware id="ishield_ror_s"/></add></diff>'}
        for path,data in self.xml.items():
            f=self.old/path
            f.parent.mkdir(parents=True,exist_ok=True)
            f.write_bytes(data)
        # Minimal fixture has one output instead of the release's 81 files.
        manifest=hashlib.sha256(b'extensions/{mod}/assets/units/size_xl/macros/ror_valkyrie_mk1_macro.xml').hexdigest()
        change=mock.object(vrofix,'MANIFEST',manifest)
        change.start()
        self.addCleanup(change.stop)
    def test_loose(self):
        dest=vrofix.install(self.mod)
        self.assertIn(b'>20<',(dest/'ext_01.dat').read_bytes())
        self.assertNotIn(b'ishield',(dest/'ext_01.dat').read_bytes())
        self.assertFalse(self.old.exists())
        self.old.mkdir()
        (self.old/'content.xml').write_text(f'<content id="{vrofix.OLD}" version="233"/>')
        for p,data in self.xml.items():
            (self.old/p).parent.mkdir(parents=True,exist_ok=True)
            (self.old/p).write_bytes(data)
        self.assertEqual(vrofix.install(self.mod),dest)
        self.assertFalse(self.old.exists())
    def test_corrupt_target(self):
        dest=self.base/vrofix.ID
        dest.mkdir()
        (dest/'content.xml').write_text('<content id="other"/>')
        with self.assertRaises((ValueError,OSError)):vrofix.install(self.mod)
        self.assertTrue(self.old.exists())
    def test_no_archive(self):
        with mock.dict('os.environ',{'LOCALAPPDATA':str(self.base.parent)}):
            vrofix.install(self.mod)
        self.assertEqual(list(self.base.parent.iterdir()),[self.base])
        self.assertFalse(list(self.base.rglob('*.zip')))
        self.assertEqual({p.name for p in self.base.iterdir()},{'ror','vro',vrofix.ID})
    def test_wrong_name(self):
        other=self.base/'other'
        self.old.rename(other)
        with self.assertRaises(ValueError):vrofix.install(self.mod)
        self.assertTrue(other.exists())
    def test_locked(self):
        rename=Path.rename
        def fail(p,target):
            if p==self.old:raise PermissionError('locked')
            return rename(p,target)
        with mock.object(Path,'rename',fail):
            with self.assertRaises(PermissionError):vrofix.install(self.mod)
        self.assertTrue(self.old.exists())
        self.assertFalse((self.base/vrofix.ID).exists())
    def test_packed(self):
        for p in self.xml:(self.old/p).unlink()
        (self.old/'ext_01.cat').write_text(''.join(f'{p} {len(b)} 123 {patch.digest(b)}\n' for p,b in self.xml.items()))
        (self.old/'ext_01.dat').write_bytes(b''.join(self.xml.values()))
        patch.verify_catalog(vrofix.install(self.mod),'ext_01')
    def test_version(self):
        (self.base/'vro/content.xml').write_text('<content id="ws_1696862840" version="400"/>')
        with self.assertRaises(ValueError):vrofix.install(self.mod)
        self.assertFalse((self.base/vrofix.ID).exists())
