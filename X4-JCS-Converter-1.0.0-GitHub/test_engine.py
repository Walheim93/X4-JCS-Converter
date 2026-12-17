import unittest,boron
import xml.etree.ElementTree as ET
class Engines(unittest.TestCase):
    def check(self,cls,t,selected=True):
        raw=f'<components><component name="test" class="ship_{cls}"><source geometry="assets/units/model"/><connections><connection name="con_engine_01" tags="{t}"/></connections></component></components>'
        xml,n=boron.changes(raw,'test',{'extensions/test/assets/units/model'} if selected else set())
        if n: return ET.fromstring(xml)[0].text
    def test_s(self):
        self.assertEqual(self.check('s','engine standard small '),'engine advanced small')
    def test_m(self):
        self.assertEqual(self.check('m','engine medium platformcollision  standard '),'engine medium platformcollision advanced')
    def test_exclusions(self):
        for cls,t in [('l','engine standard large'),('xl','engine standard extralarge'),('m','engine medium advanced'),('s','weapon small standard'),('s','turret small standard'),('m','medium shield standard terran'),('s','engine medium standard')]:
            self.assertIsNone(self.check(cls,t))
        self.assertIsNone(self.check('s','small standard engine',False))
    def test_equipment(self):
        for cls,t in [('m','combat symmetry_left medium standard turret unhittable'),('s','shield small unhittable standard'),('m','medium platformcollision shield standard unhittable')]:
            self.assertEqual(self.check(cls,t),t.replace('standard','advanced'))
            self.assertIsNone(self.check(cls,t,False))
