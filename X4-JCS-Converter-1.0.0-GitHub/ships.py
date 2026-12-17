"""Names are resolved only from the selected mods. Group by collision directory."""
import re
from collections import defaultdict
from xml.etree import ElementTree as ET
import patch, language

def pretty(key):
    name=key.rsplit('/',1)[-1].removesuffix('_data')
    name=re.sub(r'^ship_[a-z]{3}_(?:xs|s|m|l|xl)_','',name)
    return ' '.join(x.upper() if len(x)<=3 or any(c.isdigit() for c in x)
                    else x.capitalize() for x in re.split('[_ -]+',name) if x) or key

def sized_name(label,path):
    if label.startswith('Zubehör / Sonstiges · '):
        return label
    for part in reversed(path.replace(chr(92),'/').split('/')):
        if part.lower() in ('size_s','size_m','size_l','size_xl'):
            return f'{label}  ·  Size {part[5:].upper()}'
    return label

def catalog(mods, notes=None, preview=None):
    groups=defaultdict(set)
    labels={}
    sources={}
    texts={}
    warnings=[]
    scans=[]
    for mod in mods:
        hulls={}
        geometry={}
        try:
            entries=patch.entries(mod,xml=True)
        except (OSError,ValueError) as e:
            raise ValueError(f'{mod.name} – Mod oder Archiv nicht lesbar ({e})') from e
        count=sum(path.endswith('.jcs') for path in entries)
        scans.append((mod,hulls,geometry,count))
        for path,entry in entries.items():
            if path.endswith('.jcs'):
                key=path.rpartition('/')[0] or '.'
                groups[key].add('extensions/'+mod.name.lower()+'/'+path)
                continue
            if not path.startswith(('assets/','t/')): continue
            if entry[2]>8*1024**2:
                warnings.append('XML zu groß für Namenssuche: '+path)
                continue
            try:
                root=ET.fromstring(patch.read(entry))
            except (ET.ParseError,ValueError,LookupError,OSError):
                warnings.append('Namenssuche überspringt '+path)
                continue
            if path.startswith('t/'):
                lang=re.search(r'-l(\d+)\.xml$',path)
                preferred=language.x4_codes[language.current]
                rank=(4 if lang[1]==preferred else 3 if lang[1]=='044' else 1 if lang[1]=='049' else 0) if lang else 2
                for page in root.iter('page'):
                    for t in page.findall('t'):
                        key=(page.get('id'),t.get('id'))
                        if rank>=texts.get(key,(-1,''))[0]:
                            texts[key]=(rank,''.join(t.itertext()))
            for c in root.iter('component'):
                source=c.find('source')
                if source is not None and c.get('name'):
                    geom=source.get('geometry','').lower().replace(chr(92),'/').strip('/')
                    geometry[c.get("name").lower()]=geom
                    sources[re.sub('^extensions/[^/]+/','',geom)]=c.get('name').lower()
            for macro in root.iter('macro'):
                if not macro.get('class','').startswith('ship_'): continue
                component=macro.find('component')
                refname=component.get('ref','').lower() if component is not None else ''
                hulls[macro.get('name') or refname or path]=(refname,path)
                ident=macro.find('properties/identification')
                ref=macro.find('component')
                if ident is not None and ref is not None:
                    labels[ref.get('ref','').lower()]=(ident.get('name',''),ident.get('basename',''))
    def translate(s):
        for _ in range(6):
            if '{' not in s: break
            s=re.sub(r'\{(\d+),\s*(\d+)\}',lambda m:texts.get(m.groups(),(0,'?'))[1],s)
            if len(s)>2048: return ''
        return '' if any(c in s for c in '?{}') else re.sub(r'\([^)]*\)','',s).strip()
    if notes is not None:
        for mod,hulls,geometry,count in scans:
            prefix=mod.name+' – '
            if count:
                notes.append(prefix+f'{count} JCS-Datei(en) gefunden. „Auswahl prüfen“ testet das Format.')
            elif not hulls:
                notes.append(prefix+'Keine Schiffsdefinitionen oder JCS-Dateien erkannt.')
            else:
                notes.append(prefix+f'Schiffsdefinitionen: {len(hulls)}. Keine eigenen JCS-Dateien zum Konvertieren.')
                for macro,(ref,macro_path) in hulls.items():
                    label=next((x for x in map(translate,labels.get(ref,())) if x),pretty(macro.removesuffix('_macro')))
                    geom=geometry.get(ref,'')
                    origin='Modellquelle unklar'
                    if geom.startswith('assets/'): origin='Hauptspiel'
                    elif geom.startswith('extensions/'): origin=geom.split('/')[1]
                    if preview is not None: preview.append(f'{sized_name(label,macro_path)} · ohne eigene JCS')
                    notes.append(f'  {label} · {origin}')
    names={}
    for key in groups:
        ref=sources.get(key,key.split('/')[-1].removesuffix('_data'))
        label=next((x for x in map(translate,labels.get(ref,())) if x),'')
        if label or '/units/' in key or '/ships/' in key:
            name=label or pretty(key)
            variant=re.search(r'(?:^|_)mk_?(\d+)(?:_|$)',key.split('/')[-1])
            if variant and not re.search(r'\bmk[ ._-]*[0-9ivx]',name,re.I):
                name+=' Mk '+variant[1]
            names[key]=name
        else:
            names[key]='Zubehör / Sonstiges · '+pretty(key)
    return groups,names,warnings
