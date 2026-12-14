"""Bind GPL panels to the existing settings callbacks in the pinned ARM app.
Does not pack, upload or install an UPD.
"""
from pathlib import Path
import hashlib,json,subprocess,struct,sys
from toolchain import resolve_toolchain
P=Path(__file__).resolve().parents[1]
B=0x08000000
ARM='adb798de3f439032e45cabef2383351aa71e033f605df354b65c83c8c81665ee'
def sha(blob):return hashlib.sha256(blob).hexdigest()
def patch(folder):
    tc=resolve_toolchain()
    src=P/'experiments/menu241'
    base=P/'checkpoints/master241_a'
    raw=(base/'candidate_application.bin').read_bytes()
    assert sha(raw)==ARM
    syms=json.loads((base/'MANIFEST.json').read_bytes())['symbols']
    panel=bytearray((folder/'full.bin').read_bytes())
    s=json.loads((folder/'shortcut.bin.syms.json').read_bytes())
    assert s['TOUCH_PREV']==0x08061330
    assert panel[0x11bd7a0:len(raw)]==raw[0x11bd7a0:]
    assert panel[0xf9000:0xf9000+4084]==raw[0xf9000:0xf9000+4084]
    assert panel[0x61330:0x614e8]==raw[0x61330:0x614e8]
    for name,value in [('pe_brake_get',0x091bf510),('p199_precision_enabled',0x091c37c8),
                       ('p199_bpm_decimals_enabled',0x091c37d4),('p200_utility_table',0x091c4804)]:
        assert int(syms[name],16)==value
    start=(s['cur']+31)&~31
    ld=folder/'arm_menu.ld'
    ld.write_text('OUTPUT_FORMAT("elf32-shl")\nOUTPUT_ARCH(sh)\nENTRY(arm_read)\n'+
         'p209_selected = '+syms['p209_selected']+';\n'+
         'SECTIONS { . = '+hex(start)+'; .bridge : { *(.text*) *(.rodata*) } /DISCARD/ : { *(.comment) *(.note*) *(.eh_frame*) } }\n')
    elf=folder/'bridge.elf'
    subprocess.run([tc/'sh-elf-gcc.exe','-ml','-m4-single-only','-ffreestanding','-fno-leading-underscore',
                    '-Wall','-Werror','-Os','-nostdlib','-fno-builtin','-Wl,-T,'+str(ld),'-o',elf,src/'quick.c',src/'quick.S'],check=True)
    subprocess.run([tc/'sh-elf-objcopy.exe','-j','.bridge','-O','binary',elf,folder/'bridge.bin'],check=True)
    nm=subprocess.check_output([tc/'sh-elf-nm.exe','-n',elf],text=True)
    addr={v[2]:int(v[0],16) for line in nm.splitlines() if len(v:=line.split())==3}
    blob=(folder/'bridge.bin').read_bytes()
    assert start+len(blob)<=s['AREA_END'] and panel[start-B:start-B+len(blob)]==bytes([255])*len(blob)
    panel[start-B:start-B+len(blob)]=blob
    edits={}
    for entry,fn in [('q_read','arm_read'),('q_set','arm_pick'),('wf_current','arm_wave'),('sc_wfset','arm_color')]:
        pc=s[entry];lit=(pc+8)&~3
        assert lit>=pc+6 and start<=addr[fn]<start+len(blob)
        # jmp @r2 with r4=r0 in delay slot for q_set (r0 holds the tile option).
        data=struct.pack('<HHH',0xd200+((lit-((pc+4)&~3))//4),0x422b,0x6403 if entry=='q_set' else 9)
        data+=b'\x09\0'*((lit-pc-6)//2)+struct.pack('<I',addr[fn])
        pos=pc-B
        assert panel[pos:pos+len(data)]==(folder/'shortcut.bin').read_bytes()[pos:pos+len(data)]
        edits[entry]=[hex(pc),hex(addr[fn]),panel[pos:pos+len(data)].hex(),data.hex()]
        panel[pos:pos+len(data)]=data
    vals=[0,1,2,0,1,2,0,1,0,1]
    for i,val in enumerate(vals):
        struct.pack_into('<IBBBB',panel,s['OPTS']-B+i*8,i,val,4,0,0)
    # No PLAYHEAD switch in ARM. Make its blank artwork non-interactive.
    for i,tile in enumerate(s['tiles']):
        if tile[-1]==4:
            assert tile[4]==s['PH_G']
            struct.pack_into('<4H',panel,s['TILES']-B+12*i,0,0,0,0)
            panel[s['TILES']-B+12*i+11]=0
    assert all(0<=i<10 for i in range(len(s['QUICK']))) and len(s['QUICK'])==10
    # UI root table moved by the two nested menu stages. Keep the 24-mode
    # guard and every old entry, including the rejection of menu modes 24..27.
    full=json.loads((folder/'full.bin.syms.json').read_bytes())
    original=0xe7367a8
    prior=original-0xe709f28+0xe36fcc
    moved=full['REC7']
    assert struct.unpack_from('<I',panel,0xdd2db8)[0]==moved
    assert panel[moved-B:moved-B+576]==raw[prior:prior+576]
    loads={0x8083918:0x808385e,0x80f9384:0x80f935a,0x91bf26c:0x91beffa,
           0x91bf444:0x91bf33a,0x91c4540:0x91c4508}
    assert panel.count(struct.pack('<I',original))==len(loads)
    for slot,load in loads.items():
        assert [j for j in range(slot-1024,slot,2) if panel[j-B+1]>>4==13
                and ((j+4)&~3)+panel[j-B]*4==slot]==[load]
        assert struct.unpack_from('<I',panel,slot-B)[0]==original
        struct.pack_into('<I',panel,slot-B,moved)
    assert panel[0x11c471c:0x11c471c+28]=='MAIN 2.41 TEST'.encode('utf-16le')
    panel[0x11c471c:0x11c471c+28]='MAIN 2.42 TEST'.encode('utf-16le')
    edits['display_table']=[hex(moved),[hex(k) for k in loads]]
    changes=[i for i,(l,r) in enumerate(zip(raw,panel)) if l!=r]
    groups=[]
    for i in changes:
        if not groups or i>groups[-1][1]+3:groups.append([i,i+1])
        else:groups[-1][1]=i+1
    rep=dict(base=sha(raw),sha256=sha(panel),edits=edits,bridge_bytes=len(blob),bridge_sha256=sha(blob),
             diff_bytes=len(changes),sites=[[hex(a+B),hex(b+B),raw[a:b].hex(),panel[a:b].hex()] for a,b in groups],
             end=hex(len(panel)+B),physical=False)
    (folder/'ARM_MENU.json').write_text(json.dumps(rep,indent=2))
    (folder/'arm_panels.bin').write_bytes(panel)
    print(rep['sha256'],len(changes),len(groups),len(blob))
if __name__=='__main__':patch(Path(sys.argv[1]).resolve())
