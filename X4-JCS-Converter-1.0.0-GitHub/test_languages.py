import os,subprocess,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import Mock
import app,language,ships

class Languages(unittest.TestCase):
    def setUp(self):
        self.addCleanup(setattr,language,'current',language.current)
    def test_restart(self):
        with tempfile.TemporaryDirectory() as d:
            old=Path(d)/'X4_JCS_Converter'/'language.txt'
            old.parent.mkdir()
            old.write_text('de')
            result=subprocess.check_output([sys.executable,'-B','-c','import app,language; print(language.current)'],env=dict(os.environ,APPDATA=d))
            self.assertEqual(result.strip(),b'en')
            self.assertEqual(old.read_text(),'de')
            self.assertFalse(hasattr(app,'choose_language'))
    def test_display(self):
        self.assertEqual(len(language.options),6)
        for code in language.options:
            language.current=code
            for key in (*language.labels,*language.phrases):
                self.assertTrue(language.tr(key).strip())
                if code!='de': self.assertNotEqual(language.tr(key),key)
            self.assertIn('3',language.tr('3 Patches installieren'))
            self.assertIn('2',language.tr('OK 2 Patches installiert. Aktivierung im X4-Erweiterungsmenü prüfen.'))
    def test_dropdown(self):
        w=Mock(busy=False)
        w.mods.checked={'example'}
        w.parts.checked={'model'}
        for i,code in enumerate(language.options):
            w.lang_button.current.return_value=i
            app.Window.switch_language(w)
            self.assertEqual(language.current,code)
            self.assertEqual(w.mods.checked,{'example'})
            self.assertEqual(w.parts.checked,{'model'})
    def test_names(self):
        with tempfile.TemporaryDirectory() as d:
            m=Path(d)
            (m/'assets').mkdir()
            (m/'t').mkdir()
            (m/'assets/test.xml').write_text('<macro name="a" class="ship_m"><component ref="ref"/><properties><identification name="{123,4}"/></properties></macro>')
            for code,num in language.x4_codes.items():
                (m/f't/0001-l{num}.xml').write_text(f'<language><page id="123"><t id="4">{code}</t></page></language>')
            for code in language.options:
                language.current=code
                items=[]
                ships.catalog([m],[],items)
                self.assertTrue(items[0].startswith(code))
