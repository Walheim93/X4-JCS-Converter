"""Read-only comparison for walheim93's original 1.0.0 executable."""
import hashlib
import marshal
from pathlib import Path
import struct
import sys
import zlib

if len(sys.argv) != 2 or sys.flags.optimize:
    sys.exit('Run python verify_original.py <original.exe> without optimization')
data = Path(sys.argv[1]).read_bytes()
if hashlib.sha256(data).hexdigest() != '343abba87ebd83bef86d72e11cb70d0ad5126669cb12036aa2ce793e96092d08':
    sys.exit('Different executable. No archive parsing performed.')
root = Path(__file__).parent
_, size, offset, length, _, _ = struct.unpack_from('!8sIIII64s', data, -88)
base = len(data) - size
entries = {}
while length:
    at = base + offset
    n, pos, count, _, compressed, _ = struct.unpack_from('!IIIIBc', data, at)
    name = data[at+18:at+n].split(b'\0')[0].decode()
    raw = data[base+pos:base+pos+count]
    entries[name] = zlib.decompress(raw) if compressed else raw
    offset += n
    length -= n

archive = entries['PYZ.pyz']
index = struct.unpack_from('!I', archive, 8)[0]
modules = dict(marshal.loads(archive[index:]))
for name in 'app boron jcs language patch repairs ships skyline steam vrofix'.split():
    path = root / (name + '.py')
    expected = compile(path.read_bytes(), path.name, 'exec')
    if name == 'app':
        actual = entries[name]
    else:
        _, pos, count = modules[name]
        actual = zlib.decompress(archive[pos:pos+count])
    if marshal.loads(actual) != expected:
        sys.exit('Bytecode mismatch for ' + name + '. Check source and Python version.')
images = [key for key in entries if key.endswith('.png')]
if len(images) != 23 or any((root / key).read_bytes() != entries[key] for key in images):
    sys.exit('Image mismatch')
print('Matched all 10 application modules and 23 PNG assets.')
