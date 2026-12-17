import queue,unittest,tempfile
from pathlib import Path
from unittest.mock import Mock,patch
import app,language
from test_patch import fixture

class Results(unittest.TestCase):
    def test_result(self):
        with tempfile.TemporaryDirectory() as d,patch.object(app,'confirm',return_value=True):
            m=Path(d)/'demo'
            m.mkdir()
            (m/'content.xml').write_text('<content id="demo"/>')
            (m/'example.jcs').write_bytes(fixture())
            w=Mock(ready=True,busy=False,bar={},q=queue.Queue())
            w.mods.checked={m}
            w.groups={'g':{'extensions/demo/example.jcs'}}
            w.parts.checked={'g'}
            w.names={'g':'Demo'}
            for install in (False,True,True):
                app.Window.start(w,install)
                lines=[]
                while True:
                    k,v=w.q.get(timeout=5)
                    if k=='done': break
                    if k=='line':lines.append(v)
                self.assertEqual('INFO Originaldateien unverändert.' in lines,not install)
                self.assertEqual('OK Installation abgeschlossen.' in lines,install)
                if install: self.assertIn('demo_patched',lines[-2])
