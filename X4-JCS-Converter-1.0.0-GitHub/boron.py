"""Generate X4 XML diffs for legacy Boron equipment and standard S/M equipment."""
import re
import xml.etree.ElementTree as ET
from collections import Counter

def changes(data,folder,selected,stats=None):
    root=ET.fromstring(data)
    if root.tag!='components': return None,0
    diff=ET.Element('diff')
    for ship in root.findall('component'):
        if ship.get('class') not in ('ship_s','ship_m','ship_l','ship_xl'): continue
        name=ship.get('name','')
        geom=ship.find('source')
        if geom is None or not re.fullmatch(r'[\w.-]+',name): continue
        path=geom.get('geometry','').lower().replace(chr(92),'/').strip('/')
        if not path.startswith('extensions/'): path='extensions/'+folder.lower()+'/'+path
        if path not in selected: continue
        points=ship.findall('connections/connection')
        counts=Counter(p.get('name') for p in points)
        for point in points:
            key=point.get('name','')
            tags=point.get('tags','').split()
            if 'advanced' in tags: continue
            if 'boron' in tags:
                old='boron'
            else:
                size={'ship_s':'small','ship_m':'medium'}.get(ship.get('class'))
                if not size or not {'standard',size} <= set(tags): continue
                roles=set(tags) & {'engine','shield','turret','weapon'}
                if len(roles)!=1 or 'weapon' in roles or ('turret' in roles and size!='medium'): continue
                if set(tags) & {'terran','component','mandatory'}: continue
                old='standard'
            if not set(tags).intersection({'engine','turret','shield','weapon'}): continue
            if not re.fullmatch(r'[\w.-]+',key) or counts[key]!=1: continue
            selector=f"/components/component[@name='{name}']/connections/connection[@name='{key}']/@tags"
            ET.SubElement(diff,'replace',sel=selector).text=' '.join('advanced' if t==old else t for t in tags)
            if stats is not None: stats[old]+=1
    if not len(diff): return None,0
    ET.indent(diff)
    return ET.tostring(diff,encoding='utf-8',xml_declaration=True),len(diff)

def collect(mod,batch,entries,read,report):
    selected={p.rsplit('/',1)[0] for p in batch}
    for path,entry in entries.items():
        if not path.endswith('.xml') or not path.startswith('assets/'): continue
        try:
            data=read(entry)
            if b'boron' not in data and b'standard' not in data: continue
            stats=Counter()
            xml,n=changes(data,mod.name,selected,stats)
        except (ET.ParseError,LookupError,ValueError,OSError) as exc:
            report(f'WARN XML – {path} – {exc}')
            continue
        if n:
            for old,count in stats.items():
                label='Boron XML' if old=='boron' else 'S/M Equipment XML'
                report(f'INFO {label} · {count} × {old} → advanced · {path}')
            yield f'extensions/{mod.name.lower()}/{path}',xml
