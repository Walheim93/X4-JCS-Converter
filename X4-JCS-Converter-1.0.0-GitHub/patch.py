"""Read-only input, staged output. Python 3.10+ standard library."""
import boron
import hashlib, re, time, tempfile, struct, os
from pathlib import Path
import xml.etree.ElementTree as ET
from jcs import convert,need

LIMIT=128*1024**2
def digest(b):
    return hashlib.md5(b,usedforsecurity=False).hexdigest()

def metadata(mod):
    xml=mod/'content.xml'
    need(xml.stat().st_size<4_000_000,'content.xml too large')
    root=ET.parse(xml).getroot()
    key=root.get('id','').strip()
    need(root.tag=='content' and key,'Missing extension ID: '+mod.name)
    return key,root.get('name',mod.name)

def generated(folder):
    if folder.name.lower().startswith('jcs9_'):
        return True
    if not folder.name.lower().endswith('_patched'):
        return False
    try:
        return ET.parse(folder/'content.xml').getroot().get('description')=='Local JCS conversion'
    except (OSError,ET.ParseError):
        return False

def target(mods):
    mods=sorted(Path(m).resolve() for m in mods)
    return mods[0].parent/('__'.join(m.name for m in mods)+'_patched')

def root_marker(path):
    if not (path/'ext_01.cat').exists(): return False
    return ET.parse(path/'content.xml').getroot().find('./dependency') is not None and (path/'content.xml').read_bytes().find(b'<!--JCS-Boron-Diff-v1-->')>=0

def existing(mods):
    dest=target(mods)
    ids=sorted(metadata(m)[0] for m in mods)
    legacy='jcs9_'+hashlib.sha256(repr(ids).encode()).hexdigest()[:12]
    found=[]
    for path in (dest,dest.parent/legacy):
        if not os.path.lexists(path): continue
        msg=f'Ordner bleibt geschützt. Kein eindeutig zugehöriger Converter-Patch – {path}'
        need(path.is_dir() and not path.is_symlink() and path.resolve()==path,msg)
        files=list(path.iterdir())
        standard={'content.xml','subst_01.cat','subst_01.dat'}
        allowed=[standard]
        if root_marker(path):
            allowed.append(standard|{'ext_01.cat','ext_01.dat'})
        need({p.name for p in files} in allowed and
             all(p.is_file() and not p.is_symlink() for p in files),msg)
        root=ET.parse(path/'content.xml').getroot()
        need(root.get('id')==path.name and root.get('description')=='Local JCS conversion'
             and sorted(d.get('id','') for d in root.findall('dependency'))==ids,msg)
        found.append(path)
    need(len(found)<2,'Alter und neuer Patch sind gleichzeitig vorhanden. Bitte die Ordner prüfen.')
    return found[0] if found else None

def active_mods(mods,selection):
    folders={p.split('/')[1] for p in selection}
    return [m for m in mods if m.name.lower() in folders]

def patched_mods(mods):
    """Match converter metadata and actual catalog entries without loading large DATs."""
    if not mods: return set()
    result=set()
    by_name={m.name.lower():m for m in mods}
    try:
        candidates=list(mods[0].parent.iterdir())
    except OSError:
        return result
    for folder in candidates:
        try:
            if not generated(folder) or folder.is_symlink(): continue
            root=ET.parse(folder/'content.xml').getroot()
            if root.get('description')!='Local JCS conversion' or root.get('id')!=folder.name: continue
            deps={d.get('id') for d in root.findall('dependency')}
            size=(folder/'subst_01.dat').stat().st_size
            if size<=0: continue
            names=set()
            total=0
            with (folder/'subst_01.cat').open(encoding='utf-8-sig') as cat:
                for line in cat:
                    path,n,stamp,md5=line.rstrip().rsplit(None,3)
                    parts=path.lower().replace(chr(92),'/').split('/')
                    if (len(parts)<3 or parts[0]!='extensions' or not parts[-1].endswith('.jcs')
                        or int(n)<=0 or not stamp.isdigit() or not re.fullmatch('[a-fA-F0-9]{32}',md5)):
                        raise ValueError('Invalid converter catalog')
                    total+=int(n)
                    names.add(parts[1])
            if total!=size: continue
            for name in names.intersection(by_name):
                mod=by_name[name]
                if metadata(mod)[0] in deps: result.add(mod)
        except (OSError,ValueError,ET.ParseError,LookupError):
            continue
    return result

def installed(mods):
    found={p for m in mods if (p:=existing([m]))}
    by_id={metadata(m)[0]:m for m in mods}
    for path in mods[0].parent.iterdir():
        if not generated(path) or not (path/'content.xml').is_file(): continue
        try:
            root=ET.parse(path/'content.xml').getroot()
        except (OSError,ET.ParseError):
            continue
        if root.get('description')!='Local JCS conversion': continue
        deps={d.get('id') for d in root.findall('dependency')}
        if len(deps)<2 or not deps.intersection(by_id): continue
        need(deps.issubset(by_id),f'{path.name} enthält weitere Mods. Zum Aufteilen alle zugehörigen Mods mit JCS-Dateien auswählen oder den Sammelpatch separat sichern und entfernen.')
        group=[by_id[k] for k in deps]
        need(existing(group)==path,f'Sammelpatch bitte prüfen – {path}')
        found.add(path)
    return tuple(sorted(found))

def publish(stages,previous,report):
    moved=[]
    placed=[]
    backup=None
    try:
        if previous:
            backup=Path(tempfile.mkdtemp(prefix='.jcs-backup-',dir=previous[0].parent))
            for path in previous:
                saved=backup/str(len(moved))
                path.rename(saved)
                moved.append((saved,path))
        for stage,dest in stages:
            need(not os.path.lexists(dest),'Zielordner hat sich geändert.')
            stage.rename(dest)
            placed.append((dest,stage))
    except Exception:
        for dest,stage in reversed(placed):
            dest.rename(stage)
        for saved,path in reversed(moved):
            saved.rename(path)
        if backup: backup.rmdir()
        raise
    if backup:
        try:
            for saved,_ in moved:
                for name in ('content.xml','subst_01.cat','subst_01.dat'):
                    (saved/name).unlink()
                for name in ('ext_01.cat','ext_01.dat'):
                    (saved/name).unlink(missing_ok=True)
                saved.rmdir()
            backup.rmdir()
        except OSError:
            report('WARN Sicherung konnte nicht vollständig entfernt werden – '+str(backup))

def discover(folder):
    folder=Path(folder).resolve()
    if (folder/'extensions').is_dir():
        folder=folder/'extensions'
    if (folder/'content.xml').is_file():
        return [] if generated(folder) else [folder]
    return sorted(p for p in folder.iterdir() if (p/'content.xml').is_file()
                  and not p.name.lower().startswith('ego_dlc_') and not generated(p))

def entries(mod,xml=False):
    suffix=(".jcs",".xml") if xml else (".jcs",)
    files={}
    cats={}
    for f in mod.iterdir():
        name=f.name.lower()
        if name.endswith('.cat'):
            m=re.fullmatch(r'ext_([0-9]{2})\.cat',name)
            need(m is not None,'Only ext_NN.cat supported: '+f.name)
            cats[int(m[1])]=f
    need(sorted(cats)==list(range(1,len(cats)+1)),'Gap in ext_NN.cat')
    for num,cat in sorted(cats.items()):
        dat=cat.with_suffix('.dat')
        pos=0
        with cat.open(encoding='utf-8-sig') as lines:
            for line in lines:
                if not line.strip(): continue
                name,size,stamp,md5=line.rstrip().rsplit(None,3)
                size=int(size)
                need(size>=0 and stamp.isdigit(),'Invalid CAT')
                name=name.replace(chr(92),'/').lower()
                if name.endswith(suffix) and not (xml and name.endswith('.xml') and name.startswith('extensions/')):
                    need(re.fullmatch('[a-fA-F0-9]{32}',md5),'Invalid CAT checksum')
                    files[name]=(dat,pos,size,md5.lower())
                pos+=size
        need(dat.stat().st_size==pos,'CAT/DAT size mismatch: '+cat.name)
    for f in mod.rglob('*'):
        if f.suffix.lower() in suffix and f.is_file():
            if f.suffix.lower()=='.xml' and (f==mod/'content.xml' or f.relative_to(mod).parts[0]=='extensions'): continue
            name=f.relative_to(mod).as_posix().lower()
            need(name not in files,'Duplicate loose/catalog path: '+name)
            need(f.resolve().is_relative_to(mod.resolve()),'External symlink')
            files[name]=(f,0,f.stat().st_size,None)
    for name in files:
        need(all(p not in ('','.','..') for p in name.split('/')) and
             not re.search(r'[:\x00-\x1f]',name) and not name.startswith('extensions/'),
             'Unsupported path: '+name)
    return files

def read(entry):
    file,pos,size,md5=entry
    need(0<size<=LIMIT,'File outside size limit')
    with file.open('rb') as f:
        f.seek(pos)
        b=f.read(size)
    need(len(b)==size and (not md5 or digest(b)==md5),'Input checksum failed: '+file.name)
    return b

def verify(folder):
    ET.parse(folder/'content.xml')
    if (folder/'ext_01.cat').exists():
        verify_catalog(folder,'ext_01')
    verify_catalog(folder,'subst_01')

def verify_catalog(folder,stem):
    with (folder/(stem+'.dat')).open('rb') as data:
        for line in (folder/(stem+'.cat')).read_text('utf-8').splitlines():
            path,n,_,md5=line.rsplit(' ',3)
            b=data.read(int(n))
            need(len(b)==int(n) and digest(b)==md5,'Output verification failed: '+path)
        need(not data.read(1),'Trailing output data')

def run(mods,install=False,exclude='',report=print,progress=lambda i,n:None,selection=None,inventory=None,replace=None):
    mods=sorted(Path(m).resolve() for m in mods)
    need(mods and len({m.parent for m in mods})==1,'Select mods from one extensions directory')
    base=mods[0].parent
    jobs={}
    ids={}
    info={}
    filters=[x.strip().lower().replace(chr(92),"/") for x in exclude.split(';') if x.strip()]
    for m in mods:
        need(re.fullmatch(r'[\w .-]+',m.name) and not m.name.lower().startswith(('ego_dlc_','jcs9_')),'Unsupported folder: '+m.name)
        key,name=metadata(m)
        need(key not in ids,'Duplicate extension ID')
        ids[key]=name
        info[m]=(key,name)
        for path,entry in entries(m).items():
            full='extensions/'+m.name.lower()+'/'+path
            if any(s in full for s in filters):
                report('EXCLUDED '+full)
                continue
            need(full not in jobs,'Duplicate path')
            jobs[full]=entry
    if inventory is not None:
        need(set(jobs)==set(inventory),'Dateiliste geändert. Bitte F5 drücken und erneut prüfen.')
    if selection is not None:
        for path in list(jobs):
            if path not in selection:
                report('EXCLUDED '+path)
                del jobs[path]
    need(jobs,'No .jcs files selected')
    active=active_mods(mods,jobs)
    previous=(replace,) if isinstance(replace,Path) else tuple(replace or ())
    if install:
        need(installed(active)==previous,'Vorhandene Patches vor dem Ersetzen bestätigen.')
    stamp=int(time.time())
    ok=done=0
    stages=[]
    with tempfile.TemporaryDirectory(dir=base if install else None) as tmp:
        for mod in active:
            dest=target([mod])
            tag=dest.name
            need(tag not in ids,'Patch-ID stimmt mit der Original-ID überein.')
            key,name=info[mod]
            batch=sorted(p for p in jobs if p.startswith('extensions/'+mod.name.lower()+'/'))
            report(f'{len(batch)} JCS | '+str(dest))
            stage=Path(tmp)/tag
            stage.mkdir()
            stages.append((stage,dest))
            with (stage/'subst_01.dat').open('wb') as dat,(stage/'subst_01.cat').open('w',encoding='utf8',newline='\n') as cat:
                for path in batch:
                    try:
                        raw=read(jobs[path])
                        b=convert(raw)
                    except (ValueError,struct.error,IndexError,OSError) as e:
                        report('SKIP '+path+' | '+str(e))
                    else:
                        ok+=1
                        if install:
                            dat.write(b)
                            cat.write(f'{path} {len(b)} {stamp} {digest(b)}\n')
                        report(f'OK {path} | {len(raw)} -> {len(b)}')
                    done+=1
                    progress(done,len(jobs))
            fixes=list(boron.collect(mod,batch,entries(mod,xml=True),read,report))
            if install:
                if fixes:
                    with (stage/'ext_01.dat').open('wb') as dat,(stage/'ext_01.cat').open('w',encoding='utf8',newline='\n') as cat:
                        for path,xml in fixes:
                            dat.write(xml)
                            cat.write(f'{path} {len(xml)} {stamp} {digest(xml)}\n')
                root=ET.Element('content',id=tag,name='JCS 9.x | '+name[:130],
                                version='100',save='0',enabled='1',sync='false',description='Local JCS conversion')
                if fixes: root.append(ET.Comment('JCS-Boron-Diff-v1'))
                ET.SubElement(root,'dependency',id=key,name=name,optional='false')
                ET.ElementTree(root).write(stage/'content.xml',encoding='utf-8',xml_declaration=True)
                verify(stage)
        report(f'{ok}/{len(jobs)} converted')
        need(ok==len(jobs),'Unsupported files. No installation. Review SKIP entries.')
        if install:
            need(installed(active)==previous,'Ziele haben sich geändert. Bitte erneut prüfen.')
            publish(stages,previous,report)
            for _,dest in stages: report('INSTALLED '+str(dest))
    return stages[0][1] if len(stages)==1 else [dest for _,dest in stages]

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('mods',nargs='+')
    parser.add_argument('--install',action='store_true')
    parser.add_argument('--exclude',default='')
    run(**vars(parser.parse_args()))

def badge_states(mods):
    installed_set=patched_mods(mods)
    states={}
    for mod in mods:
        if mod in installed_set:
            states[mod]='installed'
            continue
        try:
            if not entries(mod):
                if any(f.suffix.lower()=='.dat' and not f.with_suffix('.cat').is_file()
                       for f in mod.iterdir()):
                    continue
                states[mod]='empty'
        except (OSError,ValueError,RuntimeError):
            continue
    return states
