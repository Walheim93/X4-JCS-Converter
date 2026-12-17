"""Little-endian conversion for a restricted subset of legacy JCS streams."""
from struct import unpack_from, pack_into
def need(test, msg='Unsupported JCS layout'):
    if not test:
        raise ValueError(msg)

def u(b,i):
    return unpack_from('<I',b,i)[0]

def mesh(b):
    need(u(b,13)==len(b)-37 and b[17:21]==bytes(4) and b[-16:]==bytes(16))
    out=bytearray(b[:17]+b[21:49]+bytes(4)+b[49:-8])
    def put(i,x):
        pack_into('<I',out,i,x)
    put(13,len(b)-33)
    stack=[41]
    nodes=set()
    leaves={}
    while stack:
        i=stack.pop()
        x=u(out,i)
        n=x>>28
        if n==15:
            need(x==0xf0000000)
            continue
        p=21+4*(x&0xfffffff)
        need(73<=p<len(out)-8 and p not in nodes and p not in leaves)
        put(i,x+1)
        if n:
            leaves[p]=n
        else:
            need(p+64<=len(out)-8)
            nodes.add(p)
            stack.extend(range(p+48,p+64,4))
    need(nodes==set(range(73,73+64*len(nodes),64)) and leaves)
    k=73+64*len(nodes)
    for p,n in sorted(leaves.items()):
        need(k==p,'leaf order')
        offset=u(out,p)
        need(offset%4==0 and p+offset<len(out)-8,'vertex')
        put(p,offset//4)
        k=p+4+16*((n+3)//4)
    need(all(k<=p+u(out,p)*4 and p+u(out,p)*4+8<=len(out)-8 for p in leaves),'vertex bounds')
    put(45,((max(leaves)-21)//4+1).bit_length())
    return bytes(out)

def hull(b):
    pos=0
    out=bytearray()
    def take(n):
        nonlocal pos
        need(pos+n<=len(b),'short hull')
        out.extend(b[pos:pos+n])
        pos+=n
    def count():
        nonlocal pos
        n=u(b,pos)
        take(4)
        need(u(b,pos)==0,'count')
        pos+=4
        return n
    def shape(depth=0):
        need(depth<5)
        t=u(b,pos+4)
        take(13)
        if t in (1,6):
            if t==1:
                take(20)
            else:
                take(104)
                for size in (32,4,16,1):
                    take(count()*size)
                take(12)
            need(count()==0 and count()==1)
            need(u(b,pos)==0xffffffff)
            take(4)
        elif t in (7,9):
            if t==7:
                take(40)
                n=count()
                take(28*n)
                take(64*count())
            else:
                take(28)
                n=1
            need(count()==n,'children')
            for _ in range(n):
                shape(depth+1)
            need(count()==0,'materials')
        else:
            raise ValueError('type '+str(t))
    shape()
    need(pos==len(b),'trailing')
    return bytes(out)

def convert(b):
    need(b[:4]==bytes(4))
    # Standalone legacy box: 13-byte header, 20-byte payload, two 64-bit counts and sentinel.
    if len(b)==53 and u(b,4)==1:
        return hull(b)
    need(len(b)>64)
    return mesh(b) if u(b,4)==12 else hull(b)
