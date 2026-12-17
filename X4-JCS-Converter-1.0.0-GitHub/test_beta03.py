import unittest
from tempfile import TemporaryDirectory
from pathlib import Path, PureWindowsPath
import steam, ships

class Beta03(unittest.TestCase):
    def test_case(self):
        names=['Program Files (x86)','Steam','steamapps','common','X4 Foundations','extensions']
        p=PureWindowsPath('d:/',*(n.lower() for n in names))
        self.assertEqual(str(steam.actual_case(p,lambda _: names)),str(PureWindowsPath('D:/',*names)))

    def test_info(self):
        with TemporaryDirectory() as tmp:
            m=Path(tmp)/'test'
            a=m/'assets'
            a.mkdir(parents=True)
            notes=[]
            ships.catalog([m],notes)
            self.assertIn('Keine Schiffsdefinitionen',notes[0])
            (a/'test.xml').write_text('<root><component name="ref"><source geometry="assets/units/test_data"/></component><macro class="ship_m" name="test_macro"><component ref="ref"/><properties><identification name="Test"/></properties></macro></root>')
            notes=[]
            groups,_,_=ships.catalog([m],notes)
            self.assertFalse(groups)
            self.assertIn('Keine eigenen JCS',notes[0])
            self.assertIn('Test · Hauptspiel',notes[1])
            (m/'ext_01.cat').write_bytes(b'')
            with self.assertRaisesRegex(ValueError,'Archiv nicht lesbar'):
                ships.catalog([m],[])
