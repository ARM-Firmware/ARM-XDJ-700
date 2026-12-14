"""Build a test MAIN from exactly the preserved ARM 3.01 TEST image."""
from pathlib import Path
import hashlib, json, os, struct, subprocess, sys
P=Path(__file__).resolve().parent
BASE=0x08000000
BASE_SHA='dc0680665c8b4e1ace27ec32e1fb1725533e912a1e56cb2d5655ca790a53f269'
UPD_SHA='87e9e3621cbd898551d67d0f54b4f4a3ba484472a15fe93399d1ae72e262783d'
ZIP_SHA='80f82b2740ade579f944563b398a74662dee10de2897b8a88c36865af3a69e78'
NAME='candidate_application.bin'
def H(data):return hashlib.sha256(data).hexdigest()
def get16(d,a):return struct.unpack_from('<H',d,a-BASE)[0]
def get32(d,a):return struct.unpack_from('<I',d,a-BASE)[0]
def bounds(d,i):
    a=0x8100000+i*44
    assert 0<=i<=1018 and get32(d,a+24)==2 and get32(d,a+28)==44*i
    w,h=get16(d,a+4),get16(d,a+6)
    off=0x8100000+get32(d,a+32)
    assert off+2*w*h==0x8100000+get32(d,a+44+32)
    return off,w,h
def rgb(r,g,b):
    return struct.pack('<H',((r>>3)<<11)|((g>>2)<<5)|(b>>3))
def panel(original):
    out=bytearray(original)
    for k in range(7):
        for y in range(30+k*30,59+k*30):
            def line(x,right,val):
                out[2*(y*688+x):2*(y*688+right)]=rgb(*val)*(right-x)
            line(331,684,((21,35,53),(10,24,39))[k&1])
            line(331,332,(47,65,84))
            # The right-hand field also serves stock data if a deck is remote.
            # No permanent dividers through that fallback string.
    return bytes(out)
def assemble(folder):
    if os.environ.get('SH_ELF_BIN'):tc=Path(os.environ['SH_ELF_BIN'])
    else:
        sys.path.insert(0,str(P.parent/'phase252/tools'))
        from toolchain import resolve_toolchain
        tc=resolve_toolchain()
    elf=folder/'playlist.elf'
    subprocess.run([tc/'sh-elf-gcc.exe','-ml','-m4-single-only','-Wa,--isa=sh4','-Os','-Wall','-Wextra','-Werror','-ffreestanding','-fno-builtin','-fno-leading-underscore','-fno-strict-aliasing','-fno-unwind-tables','-nostdlib','-T',P/'playlist.ld',P/'playlist.S',P/'playlist.c','-lgcc','-o',elf],check=True)
    s=subprocess.check_output([tc/'sh-elf-objdump.exe','-t',elf],text=True)
    sym={t.split()[-1]:int(t.split()[0],16) for t in s.splitlines() if t[:1]=='0' and len(t.split())>=4}
    (folder/'listing.txt').write_bytes(subprocess.check_output([tc/'sh-elf-objdump.exe','-d',elf]))
    (folder/'playlist.json').write_text(json.dumps(sym,indent=2))
    def section(k):
        f=folder/(k+'.bin')
        subprocess.run([tc/'sh-elf-objcopy.exe','-O','binary','-j','.'+k,elf,f],check=True)
        return f.read_bytes()
    x=section('icons')
    assert len(x)==92 and x[:30]==x[30:60] and x[60:62]==b'\x23\x65'
    return sym,section('patch'),x
def build(src,folder):
    if not __debug__:raise SystemExit('Run without -O')
    folder.mkdir(parents=True,exist_ok=True)
    before=src.read_bytes()
    assert len(before)==20368432 and H(before)==BASE_SHA
    sym,code,icons=assemble(folder)
    out=bytearray(before)
    changes=[]
    def put(a,original,v,note):
        o=a-BASE
        assert 0<=o<len(out) and len(original)==len(v)>0
        assert original==before[o:o+len(v)]==out[o:o+len(v)] and original!=v
        out[o:o+len(v)]=v
        changes.append(dict(addr=hex(a),size=len(v),name=note,old=H(original),new=H(v),changed=sum(u!=w for u,w in zip(original,v))))
    def short(a,v,r,note):
        put(a,struct.pack('<H',v),struct.pack('<H',r),note)
    def hook(a,old,name):
        put(a,struct.pack('<I',old),struct.pack('<I',sym[name]),name)
    assert sym['playlist_get']==0x9286a00 and sym['state_begin']==0x9286a00+len(code)
    assert sym['state_end']<=0x9289000 and not any(before[0x1286a00:0x1289000])
    put(0x9286a00,bytes(len(code)),code,'compiled SH4 playlist')
    hook(0x8bbe45c,0x8ce08cc,'playlist_get')
    hook(0x8c256c8,0x8e12db0,'playlist_read')
    for a in (0x8ce2d00,0x8ce2e50,0x8ce3a70):hook(a,0x8ce0490,'playlist_clear')
    for a in (0x8b8f3a4,0x8b8f554,0x8b99b40):hook(a,0x8b91dbe,'playlist_put')
    a,w,h=bounds(before,849)
    assert (w,h)==(688,243) and a==0x85bc340 and get16(before,0x922fb84)==849
    bg=before[a-BASE:a-BASE+2*w*h]
    put(a,bg,panel(bg),'browser track grid')
    short(0x8e62a88,462,318,'title right')
    short(0x8e62b2c,518,374,'second field left')
    for j,a in enumerate((0x8dbdc12,0x8dbded6,0x8dbe3b2)):
        n=30 if j<2 else 32
        prev=before[a-BASE:a-BASE+n]
        assert H(prev)[:16]==('d45144def106912d' if j<2 else '42113bdded1a3ebd')
        put(a,prev,icons[30*j:30*j+n],'metadata icon '+str(j))
    assert before[0x11c471c:0x11c4738]=='MAIN 3.01 TEST'.encode('utf-16le')
    short(0x91c472c,49,50,'MAIN 3.02 TEST')
    assert len(out)==len(before) and len(changes)==16
    meta={'base':BASE_SHA,'app':H(out),'bytes':len(out),'edits':changes,'machine':H(code),'static_bytes':sym['state_end']-sym['state_begin'],'hardware':False}
    (folder/NAME).write_bytes(out)
    (folder/'LAB.json').write_text(json.dumps(meta,indent=2))
    print(folder.name,H(out),len(out),sum(x['changed'] for x in changes),len(code),meta['static_bytes'])
if __name__=='__main__':build(Path(sys.argv[1]),Path(sys.argv[2]))
