import tempfile,unittest
from pathlib import Path
import patch,ships,steam
from test_patch import fixture

class Selection(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
    def test_steam(self):
        ext=self.root/'library B/steamapps/common/Custom X4/extensions'
        ext.mkdir(parents=True)
        (ext.parent/'X4.exe').touch()
        apps=self.root/'steamapps'
        apps.mkdir()
        (apps/'libraryfolders.vdf').write_text('"0" { "path" "'+str(self.root/'library B').replace(chr(92),chr(92)*2)+'" }',encoding='utf8')
        (ext.parents[2]/'appmanifest_392160.acf').write_text('"installdir" "Custom X4"')
        self.assertEqual(steam.locate([self.root]),str(ext))
    def test_catalog(self):
        m=self.root/'sample'
        m.mkdir()
        (m/'content.xml').write_text('<content id="sample"/>')
        (m/'ext_01.dat').touch()
        rows=[]
        with (m/'ext_01.dat').open('wb') as dat:
            for path,b in [
                ('assets/units/ship_data/a.jcs',fixture()),
                ('assets/units/other_data/b.jcs',b'broken'),
                ('assets/props/engines/shared_data/c.jcs',fixture()),
                ('assets/units/ship.xml',b'<component name="abc"><source geometry="assets/units/ship_data"/></component>'),
                ('assets/macros/a.xml',b'<macro class="ship_s"><component ref="abc"/><properties><identification name="{123,4}"/></properties></macro>'),
                ('t/0001-l049.xml',b'<language><page id="123"><t id="4">Testschiff</t></page></language>')]:
                rows.append(f'{path} {len(b)} 1 {patch.digest(b)}')
                dat.write(b)
        (m/'ext_01.cat').write_text('\n'.join(rows))
        g,n,w=ships.catalog([m])
        self.assertIn('Testschiff',n.values())
        self.assertEqual(len(g),3)
        chosen={p for k in g if 'other_data' not in k for p in g[k]}
        dest=patch.run([m],True,selection=chosen,inventory=set.union(*g.values()),report=lambda s:None)
        self.assertEqual((dest/'subst_01.dat').read_bytes(),fixture(False)*2)
        self.assertEqual(patch.discover(self.root),[m])
        (m/'new.jcs').write_bytes(fixture())
        with self.assertRaises(ValueError):
            patch.run([m],inventory=set.union(*g.values()),report=lambda s:None)
