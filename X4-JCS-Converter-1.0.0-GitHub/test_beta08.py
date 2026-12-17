import unittest,tempfile
from pathlib import Path
from unittest.mock import Mock
from types import SimpleNamespace
import app,patch
from test_patch import fixture

class Clicks(unittest.TestCase):
    def setUp(self):
        c=self.c=app.Checks.__new__(app.Checks)
        c.box=Mock()
        c.box.identify_row.return_value='0'
        c.preview=Mock()
        c.changed=Mock()
        c.paint=Mock()
        c.rows=[('first','First'),('other','Other')]
        c.checked={'other'}
        c.locked=False

    def click(self,element):
        self.c.box.identify_element.return_value=element
        self.c.click(SimpleNamespace(x=50,y=10))

    def test_preview(self):
        self.click('Treeitem.text')
        self.c.preview.assert_called_once_with('first')
        self.c.changed.assert_not_called()
        self.assertEqual(self.c.checked,{'other'})

    def test_keep_existing(self):
        self.click('Treeitem.image')
        self.click('text')
        self.assertEqual(self.c.checked,{'first','other'})
        self.c.changed.assert_called_once()
        self.click('image')
        self.assertEqual(self.c.checked,{'other'})

    def test_blank(self):
        self.click('Treeitem.padding')
        self.assertEqual(self.c.checked,{'other'})

    def test_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            m=Path(tmp)/'example'
            m.mkdir()
            (m/'content.xml').write_text('<content id="demo"/>')
            self.assertEqual(patch.badge_states([m]),{m:'empty'})
            bad=m/'ext_01.cat'
            bad.write_text('broken')
            self.assertEqual(patch.badge_states([m]),{})
            bad.unlink()
            f=m/'part.jcs'
            f.write_bytes(fixture())
            self.assertEqual(patch.badge_states([m]),{})
            patch.run([m],True,report=lambda _:None)
            self.assertEqual(patch.badge_states([m]),{m:'installed'})
            f.unlink()
            self.assertEqual(patch.badge_states([m]),{m:'installed'})
