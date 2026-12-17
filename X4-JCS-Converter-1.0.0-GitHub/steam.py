"""Find existing Steam installations, without writing to Steam or the registry."""
import os
import re
from pathlib import Path

def roots():
    if os.name != 'nt':
        return
    import winreg
    for hive,key,value in [
        (winreg.HKEY_CURRENT_USER,r'Software\Valve\Steam','SteamPath'),
        (winreg.HKEY_LOCAL_MACHINE,r'SOFTWARE\WOW6432Node\Valve\Steam','InstallPath'),
        (winreg.HKEY_LOCAL_MACHINE,r'SOFTWARE\Valve\Steam','InstallPath')]:
        try:
            with winreg.OpenKey(hive,key) as handle:
                folder=winreg.QueryValueEx(handle,value)[0]
                if folder: yield Path(folder)
        except OSError:
            continue
    for var in ['ProgramFiles(x86)','ProgramFiles']:
        if os.getenv(var): yield Path(os.environ[var])/'Steam'
    for drive in 'CDEFGHIJKLMNOPQRSTUVWXYZAB':
        for name in ['Program Files (x86)/Steam','Steam','SteamLibrary','Games/Steam']:
            yield Path(drive+':/')/name

def values(path,key):
    try:
        text=path.read_text(encoding='utf-8-sig',errors='replace')
    except OSError:
        return
    for value in re.findall(r'"(?:'+key+r')"\s*"([^"]+)"',text,re.I):
        yield value.replace(chr(92)*2,chr(92))

def libraries(root):
    yield root
    for folder in ('steamapps','config'):
        for raw in values(root/folder/'libraryfolders.vdf',r'path|[0-9]+'):
            p=Path(raw)
            if p.is_absolute(): yield p

def locate(paths=None):
    fallback=''
    seen=set()
    for root in roots() if paths is None else paths:
        try:
            if not root.is_dir(): continue
            for lib in libraries(root):
                if lib in seen: continue
                seen.add(lib)
                apps=lib/'steamapps'
                manifest=apps/'appmanifest_392160.acf'
                names=list(values(manifest,'installdir'))+['X4 Foundations']
                for name in names:
                    if Path(name).name!=name or name in ('.','..'): continue
                    game=apps/'common'/name
                    ext=game/'extensions'
                    if ext.is_dir():
                        if (game/'X4.exe').is_file(): return str(ext)
                        if not fallback: fallback=str(ext)
        except (ValueError,OSError):
            continue
    return fallback

def display_path(raw):
    if not raw or os.name != 'nt':
        return raw
    from pathlib import PureWindowsPath
    return str(actual_case(PureWindowsPath(raw), os.listdir))

def actual_case(path, listing):
    anchor = path.anchor
    if not anchor:
        return path
    if path.drive.endswith(':'):
        anchor = anchor.upper()
    current = type(path)(anchor)
    for part in path.parts[1:]:
        try:
            names = listing(str(current))
            if part not in names:
                part = next((n for n in names if n.casefold()==part.casefold()), part)
        except OSError:
            pass
        current /= part
    return current
