"""Incremental browser build for the exact ARM 3.00 TEST MAIN image."""
from pathlib import Path
import hashlib, json, os, struct, subprocess, sys
P=Path(__file__).resolve().parent
BASE=0x08000000
BASE_SHA='89e92a125c34d993fe13c5c8904c56468b3cbe4b560ec4ba02e2e4403eee624b'
UPD_SHA='00b99f88cc00d5607059a9f01d3f9dd034378d69402f6074364288024e1d4fa4'
ZIP_SHA='db214202b393fc37fb43663a87d7d43f2abddf7f119bf55fb0c4ad1e949cedf0'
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
def list_panel(original,detailed):
    # The original header is overlaid by the source-colour sprite.
    # Retain it and the exact scroll rail, footer and colour-key gutter.
    out=bytearray(original)
    def line(y,x,right,val):
        assert 12<=x<right<=684
        out[2*(y*688+x):2*(y*688+right)]=rgb(*val)*(right-x)
    for k in range(7):
        alt=k&1
        for y in range(30+k*30,60+k*30):
            line(y,12,684,((24,32,49),(15,21,34))[alt])
            if detailed:
                line(y,12,91,((17,25,42),(10,17,28))[alt])
                line(y,91,92,(46,67,86))
                line(y,472,684,((21,35,53),(10,24,39))[alt])
                line(y,471,472,(47,65,84))
            if y%30==29:line(y,12,684,(37,48,64))
    line(28,12,684,(25,91,146))
    line(29,12,684,(21,48,74))
    return bytes(out)
def select_row(original):
    out=bytearray(original)
    for y in range(30):
        # x=92..96 is before the native track icon, which starts at 98.
        line=rgb(0,193,255)*4+rgb(213,241,255)+rgb(246,250,255)*586
        if y in (0,29):line=rgb(0,183,254)*4+rgb(192,225,249)*587
        out[1184*y:1184*y+1182]=line
    return bytes(out)
def assemble(folder):
    if os.environ.get('SH_ELF_BIN'):tc=Path(os.environ['SH_ELF_BIN'])
    else:
        sys.path.insert(0,str(P.parent/'phase252/tools'))
        from toolchain import resolve_toolchain
        tc=resolve_toolchain()
    obj=folder/'columns.o'
    pad=folder/'columns.bin'
    subprocess.run([tc/'sh-elf-as.exe','-little','--isa=sh4','-o',obj,P/'columns.S'],check=True)
    subprocess.run([tc/'sh-elf-objcopy.exe','-O','binary','-j','.text',obj,pad],check=True)
    x=pad.read_bytes()
    assert len(x)==92 and x[:30]==x[30:60] and x[60:62]==b'\x23\x65'
    return x
def build(src,folder):
    if not __debug__:raise SystemExit('Run without -O')
    folder.mkdir(parents=True,exist_ok=True)
    before=src.read_bytes()
    assert len(before)==20368432 and H(before)==BASE_SHA
    code=assemble(folder)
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
    def asset(i):
        start,w,h=bounds(before,i)
        assert (w,h)==((592,30) if i==911 else (688,243))
        return start,before[start-BASE:start-BASE+2*w*h]
    # The 68th background object is initialized via the ROM -> RAM copy.
    # Its unchanged image has an exact duplicate at ID 851. Free ID 849
    # without expanding any directory, decoding pool or screen bitmap.
    p,base=asset(847)
    q,duplicate=asset(849)
    assert duplicate==asset(851)[1]
    assert get32(before,0x8e393e4)==0xe70bb18
    ui=0x8e36fcc+(0xe70bb18-0xe709f28)
    assert ui==0x08e38bbc and get32(before,ui+12)==849
    short(ui+12,849,851,'same initial bitmap')
    rec=get32(before,0x08dd2db8)
    assert rec==0x922fb14 and get32(before,rec+96)==2
    assert [get32(before,rec+96+a) for a in (4,8)]==[6,2]
    assert [m for m in range(24) if get32(before,rec+m*24+4)==6]==[4]
    assert [m for m in range(24) if get32(before,rec+m*24+8)==2]==[4]
    short(rec+96+16,847,849,'two-column browser background')
    put(p,base,list_panel(base,False),'native full-width lists')
    put(q,duplicate,list_panel(base,True),'two-column row grid')
    p,orig=asset(911)
    put(p,orig,select_row(orig),'track selection')
    # The native metadata column retains its font, icon and marquee.
    short(0x8e62a88,374,464,'title right')
    short(0x8e62b2c,440,510,'metadata left')
    edge=bytes.fromhex('136008880889168802ed184d078f9a7d01ed184d03a0567d01ed184d6f7d')
    normal=bytes.fromhex('d3600888048f236501ec184c08a06f7c168802ec184c038f9a7c01ec184c567c')
    for j,a in enumerate((0x8dbdc12,0x8dbded6,0x8dbe3b2)):
        put(a,edge if j<2 else normal,code[30*j:30*j+(30 if j<2 else 32)],'metadata icon '+str(j))
    assert before[0x11c471c:0x11c4738]=='MAIN 3.00 TEST'.encode('utf-16le')
    short(0x91c472c,48,49,'MAIN 3.01 TEST')
    assert len(out)==len(before) and len(changes)==11
    meta={'base':BASE_SHA,'app':H(out),'bytes':len(out),'edits':changes,'machine':H(code),'hardware':False}
    (folder/NAME).write_bytes(out)
    (folder/'LAB.json').write_text(json.dumps(meta,indent=2))
    print(folder.name,H(out),len(out),sum(x['changed'] for x in changes))
if __name__=='__main__':
    build(Path(sys.argv[1]),Path(sys.argv[2]))
