import tempfile,unittest
from pathlib import Path
import patch,app
from test_patch import fixture

class Status(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base=Path(tmp.name)
        self.mods=[self.base/name for name in ('one','two')]
        for m in self.mods:
            m.mkdir()
            (m/'content.xml').write_text(f'<content id="{m.name}"/>')
            (m/'part.jcs').write_bytes(fixture())
    def install(self):
        return patch.run(self.mods[:1],True,report=lambda _:None)
    def test_header(self):
        self.assertEqual(app.TITLE,'X4: Foundations / JCS Converter - 9.x / 1.0.0')
        head,rgb=app.skyline.banner().split(b'255\n',1)
        self.assertEqual(head,b'P6\n2172 172\n')
        self.assertEqual(len(rgb),2172*172*3)
        for step in (1,2):
            center=rgb[86*2172*3:87*2172*3]
            self.assertGreater(max(center[1450*3:1550*3:3*step]),240)
        for size in (20,24,30,40):
            self.assertTrue(Path(__file__).with_name(f'installed{size}.png').is_file())
    def test_status(self):
        self.assertFalse(patch.patched_mods(self.mods))
        folder=self.install()
        self.assertEqual(patch.patched_mods(self.mods),{self.mods[0]})
        (folder/'subst_01.dat').unlink()
        self.assertFalse(patch.patched_mods(self.mods))
    def test_not_installed(self):
        (self.base/'one_patched').mkdir()
        patch.run(self.mods,False,report=lambda _:None)
        self.assertFalse(patch.patched_mods(self.mods))
    def test_wrong_dependency(self):
        self.install()
        (self.mods[0]/'content.xml').write_text('<content id="other"/>')
        self.assertFalse(patch.patched_mods(self.mods))
    def test_batch(self):
        a,b=patch.run(self.mods,True,report=lambda _:None)
        self.assertEqual(patch.patched_mods(self.mods),set(self.mods))
        (a/'subst_01.cat').write_text('invalid')
        self.assertEqual(patch.patched_mods(self.mods),{self.mods[1]})
