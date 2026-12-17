import unittest
from pathlib import Path
import app, ships

class ShipSizes(unittest.TestCase):
    def test_ror(self):
        key='assets/units/size_xl/ror_astraeus_data'
        self.assertEqual(app.catalog_rows({key:set(range(32))},{key:'Astraeus Mk1'})[0][1],
                         'Astraeus Mk1  ·  Size XL  ·  32')
    def test_sizes(self):
        for size in ['S','M','L','XL']:
            self.assertEqual(ships.sized_name('Ship',rf'assets\units\size_s\SIZE_{size}\model_data'),'Ship  ·  Size '+size)
    def test_missing(self):
        self.assertEqual(ships.sized_name('Ship','assets/units/size_xl_extra/model'),'Ship')
        name='Zubehör / Sonstiges · Engine'
        self.assertEqual(ships.sized_name(name,'assets/props/size_m/engine'),name)
    def test_whale(self):
        for n in (16,20,24,32,40,48,64):
            data=Path(__file__).with_name(f'whale{n}.png').read_bytes()
            self.assertEqual(data[16:24],n.to_bytes(4,'big')*2)
