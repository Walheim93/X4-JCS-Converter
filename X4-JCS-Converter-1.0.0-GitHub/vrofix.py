"""Generate a standalone replacement for the legacy RoR VRO bridge."""
import hashlib
import os, re, time, tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
import patch
import repairs

ID = 'ror_vro_9x'
OLD = 'ws_2065619828'
VRO = 'ws_1696862840'
MISSING = 'RoR VRO 2.33 + VRO 5.02'
PATH = 'extensions/ror/assets/'

def sources(mod):
    found = {}
    for folder in mod.parent.iterdir():
        if not (folder/'content.xml').is_file():
            continue
        try:
            root = ET.parse(folder/'content.xml').getroot()
        except (OSError, ET.ParseError):
            continue
        key = root.get('id')
        if key in (OLD,VRO):
            if key in found:
                raise ValueError('Duplicate ID: '+key)
            found[key]=(folder,root.get('version'))
    if (patch.metadata(mod)[0]!=repairs.ROR or OLD not in found or VRO not in found
            or found[OLD][1]!='233' or found[VRO][1]!='502'):
        raise ValueError(MISSING)
    return found[OLD][0]

def inputs(folder):
    # Regular converter enumeration omits nested extension patches by design.
    items={}
    def wanted(key):
        return key.endswith('.xml') and (key.startswith(PATH) or key=='libraries/wares.xml')
    def add(key,entry):
        if not re.fullmatch(r'[a-z0-9_./-]+',key) or '..' in key or key in items:
            raise ValueError(key)
        items[key]=entry
    for cat in sorted(folder.glob('ext_*.cat')):
        dat=cat.with_suffix('.dat')
        pos=0
        with cat.open(encoding='utf-8-sig') as lines:
            for line in lines:
                if not line.strip(): continue
                key,n,_,digest=line.rsplit(None,3)
                key=key.lower().replace(chr(92),'/')
                n=int(n)
                if n<0: raise ValueError(key)
                if wanted(key): add(key,(dat,pos,n,digest.lower()))
                pos+=n
        if dat.stat().st_size!=pos: raise ValueError(str(dat))
    for f in folder.rglob('*'):
        key=f.relative_to(folder).as_posix().lower()
        if wanted(key) and f.is_file() and f.resolve().is_relative_to(folder.resolve()):
            add(key,(f,0,f.stat().st_size,None))
    return items

def convert(entries, folder_name):
    if 'libraries/wares.xml' not in entries or not any('ror_valkyrie_mk1_macro.xml' in p for p in entries):
        raise ValueError(MISSING)
    for path,entry in sorted(entries.items()):
        if path.endswith('/weapon_ror_railgun_bullet_macro.xml'):
            continue  # no such target in RoR
        diff=ET.fromstring(patch.read(entry))
        if diff.tag!='diff': raise ValueError(path)
        for op in list(diff):
            sel=op.get('sel','')
            if path=='libraries/wares.xml':
                if not op.findall('owner') or op.findall('ware'):
                    diff.remove(op)
                continue
            if op.tag=='replace' and not len(op) and not (op.text or '').strip():
                diff.remove(op)
                continue
            if (op.text or '').strip()=='storage_arg_l_destroyer_01_b_macro':
                diff.remove(op)
                continue
            if 'comment()' in sel or (op.tag=='remove' and 'loadout/macros/shield' in sel):
                diff.remove(op)
                continue
            if op.tag=='add':
                for child in list(op):
                    if b'ishield' in ET.tostring(child).lower():
                        op.remove(child)
                if not len(op): diff.remove(op)
            elif b'ishield' in ET.tostring(op).lower():
                diff.remove(op)
        if not len(diff): continue
        if path.startswith(PATH):
            path='extensions/'+folder_name.lower()+'/'+path[len('extensions/ror/'):]
        raw=ET.tostring(diff,encoding='utf-8',xml_declaration=True)
        if b'ishield' in raw.lower(): raise ValueError(path)
        yield path,raw

# Normalized target paths of the 81 verified RoR VRO 2.33 diffs.
MANIFEST = 'fed7a36887bb35a83881a24b26692272a2b2b90a2d06e13c5e8e5de32041d237'

def plain(p):
    info=p.lstat()
    if p.is_symlink() or getattr(info,'st_file_attributes',0) & 0x400:
        raise ValueError('Link: '+str(p))

def snapshot(folder):
    plain(folder)
    files={}
    for p in folder.rglob('*'):
        plain(p)
        if p.is_file():
            with p.open('rb') as f:
                h=hashlib.sha256()
                for block in iter(lambda:f.read(1048576),b''):
                    h.update(block)
            files[p.relative_to(folder).as_posix()]=h.digest()
        elif not p.is_dir():
            raise ValueError(str(p))
    return files

def checked(folder,mod):
    plain(folder)
    for name in ('content.xml','ext_01.cat','ext_01.dat'):
        plain(folder/name)
    root=ET.parse(folder/'content.xml').getroot()
    if (root.tag!='content' or root.get('id')!=ID or root.get('version')!='100'
        or {d.get('id') for d in root.findall('dependency')}!={VRO,repairs.ROR}):
        raise ValueError(str(folder))
    patch.verify_catalog(folder,'ext_01')
    paths=[]
    records={}
    with (folder/'ext_01.dat').open('rb') as dat:
        for line in (folder/'ext_01.cat').read_text('utf-8').splitlines():
            key,n,_,_=line.split()
            paths.append(key.replace('extensions/'+mod.name.lower()+'/', 'extensions/{mod}/',1))
            data=dat.read(int(n))
            root=ET.fromstring(data)
            if root.tag!='diff' or not len(root) or b'ishield' in data.lower():
                raise ValueError(key)
            records[key]=hashlib.sha256(data).digest()
    if hashlib.sha256('\n'.join(sorted(paths)).encode()).hexdigest()!=MANIFEST:
        raise ValueError('RoR VRO 2.33: XML (81)')
    return records


def install(mod):
    mod=mod.resolve()
    old=sources(mod)
    dest=mod.parent/ID
    if old.name.lower()!='ror_vro' or old==mod:
        raise ValueError('ror_vro: '+str(old))
    files=snapshot(old)
    if 'content.xml' not in files:
        raise ValueError(str(old))
    root=ET.Element('content',id=ID,name='RoR - VRO 5.02 Compatibility (Test 1)',
        description='RoR VRO balance without legacy internal shields. Disable original RoR VRO.',
        version='100',enabled='1',save='0',sync='false')
    for key in (VRO,repairs.ROR):
        ET.SubElement(root,'dependency',id=key,optional='false')
    with tempfile.TemporaryDirectory(dir=mod.parent,prefix='.jcs-vro-') as tmp:
        stage=Path(tmp)/ID
        stage.mkdir()
        stamp=int(time.time())
        with (stage/'ext_01.cat').open('w',encoding='utf-8',newline='\n') as cat,(stage/'ext_01.dat').open('wb') as dat:
            for key,raw in convert(inputs(old),mod.name):
                dat.write(raw)
                cat.write(f'{key} {len(raw)} {stamp} {patch.digest(raw)}\n')
        ET.ElementTree(root).write(stage/'content.xml',encoding='utf-8',xml_declaration=True)
        expected=checked(stage,mod)
        exists=os.path.lexists(dest)
        if exists and checked(dest,mod)!=expected:
            raise ValueError('ror_vro_9x: XML mismatch')
        if sources(mod)!=old or snapshot(old)!=files:
            raise ValueError(str(old))
        if not exists:
            patch.publish([(stage,dest)],(),print)
        try:
            if checked(dest,mod)!=expected or snapshot(old)!=files:
                raise ValueError(str(dest))
            # Remove the old name atomically, before deleting any old file.
            retired=Path(tmp)/'retired'
            old.rename(retired)
        except Exception:
            if not exists:
                dest.rename(stage)
            raise
        # TemporaryDirectory removes the retired tree on exit.
    return dest
