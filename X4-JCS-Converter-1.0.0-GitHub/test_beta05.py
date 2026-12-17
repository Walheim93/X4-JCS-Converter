import tempfile,unittest
from pathlib import Path
from unittest.mock import patch as mock
import xml.etree.ElementTree as ET
from test_patch import fixture
import patch

class Batch(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base=Path(tmp.name)
        self.mods=[self.base/name for name in ('lint_paranid_guard','ship_variation_expansion')]
        for m in self.mods:
            m.mkdir()
            (m/'content.xml').write_text(f'<content id="id_{m.name}" name="{m.name}"/>')
            (m/'same.jcs').write_bytes(fixture())
    def build(self,**kw):
        return patch.run(self.mods,True,report=lambda _:None,**kw)
    def test_separate(self):
        progress=[]
        paths=self.build(progress=lambda i,n:progress.append((i,n)))
        self.assertEqual(progress,[(1,2),(2,2)])
        for m,p in zip(self.mods,paths,strict=True):
            self.assertEqual(p.name,m.name+'_patched')
            self.assertEqual(patch.metadata(p)[0],p.name)
            root=ET.parse(p/'content.xml')
            self.assertEqual([x.get('id') for x in root.findall('dependency')],['id_'+m.name])
            lines=(p/'subst_01.cat').read_text().splitlines()
            self.assertEqual([x.split()[0] for x in lines],['extensions/'+m.name+'/same.jcs'])
            patch.verify(p)
        self.assertEqual(patch.discover(self.base),self.mods)
    def test_split(self):
        old=patch.target(self.mods)
        old.mkdir()
        root=ET.Element('content',id=old.name,description='Local JCS conversion')
        for m in self.mods: ET.SubElement(root,'dependency',id='id_'+m.name)
        ET.ElementTree(root).write(old/'content.xml')
        for ext in ('cat','dat'): (old/('subst_01.'+ext)).touch()
        with self.assertRaises(ValueError): patch.installed(self.mods[:1])
        self.assertEqual(patch.installed(self.mods),(old,))
        self.assertEqual(len(self.build(replace=(old,))),2)
        self.assertFalse(old.exists())
    def test_rollback_second(self):
        paths=self.build()
        original=Path.rename
        for p in paths: (p/'subst_01.dat').write_bytes(b'old')
        def fail(src,dst):
            if dst==paths[1] and src.name==dst.name: raise OSError('blocked')
            return original(src,dst)
        with mock.object(Path,'rename',fail),self.assertRaises(OSError):
            self.build(replace=paths)
        for p in paths: self.assertEqual((p/'subst_01.dat').read_bytes(),b'old')
    def test_invalid_second(self):
        (self.mods[1]/'same.jcs').write_bytes(b'bad')
        with self.assertRaises(ValueError): self.build()
        self.assertEqual(sorted(self.base.iterdir()),self.mods)
    def test_skip(self):
        self.build(selection={'extensions/lint_paranid_guard/same.jcs'})
        self.assertFalse(patch.target(self.mods[1:]).exists())
