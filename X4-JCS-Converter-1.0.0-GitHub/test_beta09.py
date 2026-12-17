import unittest
from unittest.mock import Mock
from pathlib import Path
from types import SimpleNamespace
import app

class Preview(unittest.TestCase):
    def setUp(self):
        w=self.w=app.Window.__new__(app.Window)
        w.preview_rows=[]
        w.preview_id=1
        w.mods=SimpleNamespace(checked={Path('one')})
        w.parts=SimpleNamespace(rows=[('fixed','Fixed')],checked={'fixed'},box=Mock())
        w.parts.box.yview.return_value=(0,1)
        w.preview_data=(Path('two'),['Fury','Zubehör'])

    def test_temporary(self):
        w=self.w
        w.draw_preview()
        self.assertEqual(w.preview_rows,['1','2'])
        self.assertEqual(w.parts.checked,{'fixed'})
        w.dismiss_preview()
        w.parts.box.delete.assert_called_once_with('1','2')
        self.assertEqual(w.parts.rows,[('fixed','Fixed')])
        self.assertEqual(w.mods.checked,{Path('one')})
        self.assertIsNone(w.preview_data)

    def test_no_duplicate(self):
        self.w.mods.checked.add(Path('two'))
        self.w.draw_preview()
        self.w.parts.box.insert.assert_not_called()

    def test_without_checked(self):
        w=self.w
        w.parts.rows=[]
        w.mods.checked.clear()
        w.parts.checked.clear()
        w.draw_preview()
        self.assertEqual(w.preview_rows,['0','1'])
        self.assertFalse(w.parts.checked)
        w.dismiss_preview()
        self.assertFalse(w.preview_rows)

    def test_order(self):
        self.assertEqual(app.catalog_rows({'a':{1},'b':{2,3}},{'a':'Zubehör','b':'Fury'}),
                         [('b','Fury  ·  2'),('a','Zubehör  ·  1')])
