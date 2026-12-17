"""Optional, standalone RoR fix. Never called by patch.run."""
import os
import tempfile
import time
from pathlib import Path
import xml.etree.ElementTree as ET
import patch

ID = 'ror_bsgm_fix'
ROR = 'ws_1705279348'
PATH = 'assets/props/weaponsystems/weapon_ror_bsg_01.xml'
PARTS = ('part_main', 'part_decals', 'part_rotator2', 'part_rotator', 'part_barrel')

def legacy(mod):
    folder = patch.target([mod])
    data = folder / 'ext_01.dat'
    return (patch.generated(folder) and data.is_file() and not data.is_symlink()
            and data.stat().st_size <= patch.LIMIT and b'nocollision' in data.read_bytes())

def candidates(mods):
    result = []
    for m in mods:
        try:
            if patch.metadata(m)[0] == ROR and patch.existing([m]) and m in patch.patched_mods([m]):
                result.append(m)
        except (ValueError, OSError, ET.ParseError):
            continue
    return result

def make_diff(raw):
    root = ET.fromstring(raw)
    nodes = root.findall("./component[@name='weapon_ror_bsg_01']")
    if root.tag != 'components' or len(nodes) != 1 or nodes[0].get('class') != 'weapon':
        raise ValueError('BSGM XML')
    diff = ET.Element('diff')
    for num, part in enumerate(PARTS, 1):
        key = f'Connection{num:02}'
        path = f"component[@name='weapon_ror_bsg_01']/connections/connection[@name='{key}']"
        found = root.findall(path)
        if len(found) != 1 or found[0].find(f"parts/part[@name='{part}']") is None:
            raise ValueError('BSGM XML – ' + key)
        tags = found[0].get('tags', '').split()
        if 'part' not in tags:
            raise ValueError('BSGM XML – ' + key)
        clean = [t for t in tags if t not in ('platformcollision', 'nocollision')]
        ET.SubElement(diff,'replace',sel='/components/'+path+'/@tags').text=' '.join(clean+['nocollision'])
    ET.indent(diff)
    return ET.tostring(diff, encoding='utf-8', xml_declaration=True) + bytes([10])

def install(mod):
    if mod not in candidates([mod]) or legacy(mod):
        raise ValueError('Bitte zuerst den normalen Patch neu installieren.')
    dest = mod.parent / ID
    if os.path.lexists(dest):
        raise FileExistsError(str(dest))
    entry = patch.entries(mod, xml=True).get(PATH)
    if entry is None:
        raise ValueError('BSGM XML – '+PATH)
    data = make_diff(patch.read(entry))
    root = ET.Element('content', id=ID, name='RoR - BSGM Collision Fix', version='100',
                      enabled='1', save='0', sync='false', description='BSGM nocollision')
    ET.SubElement(root, 'dependency', id=ROR, optional='false')
    with tempfile.TemporaryDirectory(dir=mod.parent, prefix='.jcs-fix-') as tmp:
        stage = Path(tmp)/ID
        stage.mkdir()
        (stage/'ext_01.dat').write_bytes(data)
        line = f'extensions/{mod.name.lower()}/{PATH} {len(data)} {int(time.time())} {patch.digest(data)}\n'
        (stage/'ext_01.cat').write_bytes(line.encode())
        ET.ElementTree(root).write(stage/'content.xml', encoding='utf-8', xml_declaration=True)
        patch.verify_catalog(stage, 'ext_01')
        patch.publish([(stage,dest)], (), print)
    return dest
