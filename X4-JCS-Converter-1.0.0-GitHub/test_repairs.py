import tempfile,unittest
from pathlib import Path
import patch,repairs
from test_patch import fixture

class Repairs(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.m=Path(t.name)/'ror'
        self.dest=self.m.parent/repairs.ID
        weapon=self.m/repairs.PATH
        weapon.parent.mkdir(parents=True)
        (self.m/'content.xml').write_text('<content id="ws_1705279348"/>')
        (self.m/'part.jcs').write_bytes(fixture())
        parts=''.join(f'<connection name="Connection{i:02}" tags="part platformcollision iklink"><parts><part name="{name}"/></parts></connection>' for i,name in enumerate(repairs.PARTS,1))
        weapon.write_text('<components><component class="weapon" name="weapon_ror_bsg_01"><connections>'+parts+'</connections></component></components>')
    def normal(self):
        return patch.run([self.m],True,report=lambda s:None)
    def test_explicit(self):
        p=self.normal()
        self.assertFalse(self.dest.exists())
        self.assertFalse((p/'ext_01.cat').exists())
        old={f:f.read_bytes() for f in p.iterdir()}
        self.assertEqual(repairs.install(self.m),self.dest)
        self.assertEqual(old,{f:f.read_bytes() for f in p.iterdir()})
        data=(self.dest/'ext_01.dat').read_bytes()
        self.assertEqual(data.count(b'nocollision'),5)
        self.assertNotIn(b'platformcollision',data)
        with self.assertRaises(FileExistsError):repairs.install(self.m)
    def test_uninstalled(self):
        with self.assertRaises(ValueError):repairs.install(self.m)
    def test_other(self):
        (self.m/'content.xml').write_text('<content id="different"/>')
        self.normal()
        with self.assertRaises(ValueError):repairs.install(self.m)
    def test_changed(self):
        self.normal()
        (self.m/repairs.PATH).write_text('<components/>')
        with self.assertRaises(ValueError):repairs.install(self.m)
        self.assertFalse(self.dest.exists())
    def test_dialog(self):
        import app,language
        from unittest.mock import Mock,patch as mock_patch
        self.normal()
        w=Mock(busy=False)
        w.mods.rows=[(self.m,'ror')]
        with mock_patch.object(app,'tk') as tk, mock_patch.object(app,'ttk') as ttk, mock_patch.object(app,'messagebox'):
            ttk.Combobox.return_value.current.return_value=0
            tk.Toplevel.return_value.winfo_reqwidth.return_value=460
            tk.Toplevel.return_value.winfo_reqheight.return_value=290
            w.w.winfo_width.return_value=980
            w.w.winfo_height.return_value=700
            w.w.winfo_rootx.return_value=100
            w.w.winfo_rooty.return_value=100
            app.Window.repair(w)
            ok=ttk.Button.call_args_list[0].kwargs
            self.assertEqual(ok['state'],'disabled')
            tk.BooleanVar.return_value.get.return_value=False
            ok['command']()
            self.assertFalse(self.dest.exists())
            tk.BooleanVar.return_value.get.return_value=True
            ok['command']()
            self.assertTrue(self.dest.exists())
