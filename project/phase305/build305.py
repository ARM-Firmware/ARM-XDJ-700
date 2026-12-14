"""Build a test MAIN from exactly the preserved ARM 3.04 TEST image."""
from pathlib import Path
import hashlib, json, os, struct, subprocess, sys
P=Path(__file__).resolve().parent
BASE=0x08000000
BASE_SHA='60ace9f93bff9a394f13d5023839566bbc3f11ba313055480b647fe36a4e14c9'
UPD_SHA='79c359ec99d61beb126838f95c8f78078584ef5eeb3634c7ec82e4e4dbe69a76'
ZIP_SHA='b5785a06022bb9ccbf48446aef779500e6b1a62b64a1c115b9a49fecb1725507'
NAME='candidate_application.bin'
def H(data):return hashlib.sha256(data).hexdigest()
def get16(d,a):return struct.unpack_from('<H',d,a-BASE)[0]
def get32(d,a):return struct.unpack_from('<I',d,a-BASE)[0]
def assemble(folder):
    if os.environ.get('SH_ELF_BIN'):tc=Path(os.environ['SH_ELF_BIN'])
    else:
        sys.path.insert(0,str(P.parent/'phase252/tools'))
        from toolchain import resolve_toolchain
        tc=resolve_toolchain()
    elf=folder/'playlist.elf'
    subprocess.run([tc/'sh-elf-gcc.exe','-ml','-m4-single-only','-Wa,--isa=sh4','-Os','-Wall','-Wextra','-Werror','-ffreestanding','-fno-builtin','-fno-leading-underscore','-fno-strict-aliasing','-fno-unwind-tables','-nostdlib','-T',P/'playlist.ld',P/'playlist.S',P/'playlist.c',P/'cells.S',P/'cells.c','-lgcc','-o',elf],check=True)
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
    assert sym['playlist_get']==0x92a1000 and sym['state_begin']==0x92a1000+len(code)
    assert sym['state_end']<=0x92e0000 and not any(before[0x12a1000:0x12e0000])
    put(0x92a1000,bytes(len(code)),code,'SH4 browser USB and LINK')
    put(0x9286a00,before[0x1286a00:0x1286a00+3164],bytes(3164),'retire 3.04 browser')
    for name,sites in {'playlist_get':[0x8bbe45c],'playlist_read':[0x8c256c8],'playlist_clear':[0x8ce2d00,0x8ce2e50,0x8ce3a70],'playlist_put':[0x8b8f3a4,0x8b8f554,0x8b99b40],'link_request':[0x8b8e354,0x8b8eedc,0x8b96270,0x8b9652c],'link_send':[0x8bbe44c]}.items():
        for a in sites:
            old=get32(before,a)
            assert 0x9286a00<=old<0x9286c00
            hook(a,old,name)
    hook(0x8dbe58c,0x8db7b58,'browser_icon')
    hook(0x9232230,0x91ea374,'browser_image')
    hook(0x8dbec98,0xba39cfe,'artist_scroll')
    short(0x8dbead4,0xecf0,0x4d0b,'marquee address resolver')
    put(0x8db7d06,struct.pack('<5H',0x762a,0x112a,0x2668,0x6daf,0x8d72),struct.pack('<3HI',0xd001,0x402b,0x112a,sym['artist_label']),'label address resolver')
    for j,a in enumerate((0x8dbdc12,0x8dbded6,0x8dbe3b2)):
        n=30 if j<2 else 32
        assert before[a-BASE:a-BASE+n]==icons[30*j:30*j+n]
    assert before[0x11c471c:0x11c4738]=='MAIN 3.04 TEST'.encode('utf-16le')
    short(0x91c472c,52,53,'MAIN 3.05 TEST')
    assert len(out)==len(before) and len(changes)==21
    meta={'base':BASE_SHA,'app':H(out),'bytes':len(out),'edits':changes,'machine':H(code),'static_bytes':sym['state_end']-sym['state_begin'],'hardware':False}
    (folder/NAME).write_bytes(out)
    (folder/'LAB.json').write_text(json.dumps(meta,indent=2))
    print(folder.name,H(out),len(out),sum(x['changed'] for x in changes),len(code),meta['static_bytes'])
if __name__=='__main__':build(Path(sys.argv[1]),Path(sys.argv[2]))
