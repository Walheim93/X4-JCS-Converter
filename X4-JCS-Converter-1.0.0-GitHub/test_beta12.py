from pathlib import Path
import tempfile,unittest
from test_patch import fixture
import boron,patch
import xml.etree.ElementTree as ET

class Boron(unittest.TestCase):
    def xml(self,size):
        return f"""<components><component class="ship_{size}" name="other">
        <source geometry="assets/units/size_{size}/other_data"/>
        <connections>
        <connection name="a" tags="engine boron large"/>
        <connection name="b" tags="boron medium turret"/>
        <connection name="c" tags="advanced engine medium"/>
        <connection name="d" tags="boron docking"/>
        <connection name="e" tags="advanced boron shield"/>
        <connection name="f" tags="boron weapon small"/>
        </connections></component></components>""".encode()
    def test_sizes(self):
        for size in ('s','m','l','xl'):
            data=self.xml(size)
            key=f'extensions/other/assets/units/size_{size}/other_data'
            xml,n=boron.changes(data,'other',{key})
            self.assertEqual(n,3)
            self.assertEqual([x.text for x in ET.fromstring(xml)],['engine advanced large','advanced medium turret','advanced weapon small'])
            self.assertEqual(boron.changes(data,'other',set()),(None,0))
    def test_other_mod(self):
        with tempfile.TemporaryDirectory() as tmp:
            m=Path(tmp)/'another_boron_mod'
            a=m/'assets/units/size_m'
            (a/'other_data').mkdir(parents=True)
            (m/'content.xml').write_text('<content id="other"/>')
            x=a/'other.xml'
            x.write_bytes(self.xml('m'))
            (a/'other_data/a.jcs').write_bytes(fixture())
            def run():
                return patch.run([m],True,replace=patch.existing([m]),report=lambda s:None)
            p=run()
            self.assertEqual(len(ET.parse(p/'ext_01.dat').getroot()),3)
            self.assertEqual(x.read_bytes(),self.xml('m'))
            run()
            x.write_bytes(self.xml('m').replace(b'boron',b'advanced'))
            run()
            self.assertFalse((p/'ext_01.cat').exists())
            patch.verify(p)
