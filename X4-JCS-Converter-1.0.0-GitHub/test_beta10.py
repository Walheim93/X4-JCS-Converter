import unittest,tempfile
from pathlib import Path
from unittest.mock import Mock
import app,language,ships

class Beta10(unittest.TestCase):
    def setUp(self):
        self.addCleanup(setattr,language,'current',language.current)
        c=self.c=app.Checks.__new__(app.Checks)
        c.locked=False
        c.changed=Mock()
        c.paint=Mock()
        c.rows=[('empty','A'),('normal','B'),('installed','C')]
        c.checked=set()
        c.blocked={'empty'}

    def test_locked(self):
        self.c.toggle(0)
        self.assertFalse(self.c.checked)
        self.c.changed.assert_not_called()
        self.c.all(True)
        self.assertEqual(self.c.checked,{'normal','installed'})
        self.c.all(False)
        self.assertFalse(self.c.checked)

    def test_restore(self):
        self.c.set(self.c.rows,{'empty','normal'})
        self.assertEqual(self.c.checked,{'normal'})

    def test_switch(self):
        for de,en in language.labels.items():
            language.current='en'
            self.assertEqual(language.tr(de),en)
            language.current='de'
            self.assertEqual(language.tr(de),de)
        language.current='en'
        self.assertEqual(language.tr('2 Patches installieren'),'Install 2 patches')
        self.assertEqual(language.tr('INFO Demo – Keine eigenen JCS-Dateien zum Konvertieren.'),'INFO Demo – No custom JCS files to convert.')

    def test_names(self):
        with tempfile.TemporaryDirectory() as tmp:
            m=Path(tmp)
            (m/'assets').mkdir()
            (m/'t').mkdir()
            (m/'assets/test.xml').write_text('<macro name="a" class="ship_m"><component ref="ref"/><properties><identification name="{123,4}"/></properties></macro>')
            for code,label in [('049','Schiff'),('044','Ship')]:
                (m/f't/0001-l{code}.xml').write_text(f'<language><page id="123"><t id="4">{label}</t></page></language>')
            for language.current,label in [('de','Schiff'),('en','Ship')]:
                items=[]
                ships.catalog([m],[],items)
                self.assertTrue(items[0].startswith(label))
