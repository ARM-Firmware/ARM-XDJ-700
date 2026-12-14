"""Build a test MAIN from exactly the preserved ARM 3.02 TEST image."""
from pathlib import Path
import hashlib, json, os, struct, subprocess, sys
P=Path(__file__).resolve().parent
BASE=0x08000000
BASE_SHA='9f4d7c1c1adba9257a759b4d1eddc25683f5b85f0c424dd9449ecf277adaa845'
UPD_SHA='de1a9e6d2baca4cfacf7a618d264bd179f1a14b3edd67a15fe9ca4006babfceb'
ZIP_SHA='9e87a8c264e1c88f22f4c40ac6b260e3c1146d36dbeed0f420ddfb82093fbe91'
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
    assert sym['state_end']<=0x9289000
    assert H(before[0x1286a00:0x1286a00+2628])=='5c84aa67cbc92f97e87b146a3590417791943dd8d59e18ab42a9c04aee3b3996'
    assert len(code)>2628 and not any(before[0x1286a00+2628:0x1289000])
    put(0x9286a00,before[0x1286a00:0x1286a00+len(code)],code,'SH4 browser USB and LINK')
    assert get32(before,0x8bbe45c)==sym['playlist_get']
    hook(0x8c256c8,0x9286a68,'playlist_read')
    for a in (0x8ce2d00,0x8ce2e50,0x8ce3a70):hook(a,0x9286ac0,'playlist_clear')
    for a in (0x8b8f3a4,0x8b8f554,0x8b99b40):hook(a,0x9286a98,'playlist_put')
    for a in (0x8b8e354,0x8b8eedc,0x8b96270,0x8b9652c):hook(a,0x8b742b4,'link_request')
    hook(0x08bbe44c,0x08bd3234,'link_send')
    short(0x8bbdf04,0x7fa0,0x7f88,'page private tail +24')
    short(0x8bbe41c,0x7f60,0x7f78,'page restore +24')
    for j,a in enumerate((0x8dbdc12,0x8dbded6,0x8dbe3b2)):
        n=30 if j<2 else 32
        assert before[a-BASE:a-BASE+n]==icons[30*j:30*j+n]
    assert before[0x11c471c:0x11c4738]=='MAIN 3.02 TEST'.encode('utf-16le')
    short(0x91c472c,50,51,'MAIN 3.03 TEST')
    assert len(out)==len(before) and len(changes)==16
    meta={'base':BASE_SHA,'app':H(out),'bytes':len(out),'edits':changes,'machine':H(code),'static_bytes':sym['state_end']-sym['state_begin'],'hardware':False}
    (folder/NAME).write_bytes(out)
    (folder/'LAB.json').write_text(json.dumps(meta,indent=2))
    print(folder.name,H(out),len(out),sum(x['changed'] for x in changes),len(code),meta['static_bytes'])
if __name__=='__main__':build(Path(sys.argv[1]),Path(sys.argv[2]))
