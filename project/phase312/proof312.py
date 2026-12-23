"""Render the two producer outputs using the SH4 bitmap cells dumped by GDB.
It is a synthetic page, not a photograph or a full display emulation."""
from regress import *
import struct,re
from PIL import Image
folder=P/'qa/cells'
def rows(kind):
    log=(P/'qa'/kind/'candidate.log').read_text()
    return re.findall(r'^(?:row|link) \[(.*)\]$',log,re.M)
entries=rows('route')
assert len(entries)==7 and rows('link')==entries
assert all(v[:2]=='||' and v[15]=='|' for v in entries)
def load():
    src=(P/'cells_test.c').read_text()
    src=src[:src.index(' for(U i=0;i<32;i++)for(U j=0;j<7;j++)row_case')]+''.join(
        ' row_case(%d,1,1,%d);\n'%(i,i) for i in range(7))+' say("ready");\n return 0;\n}\n'
    a=src.index(' static const char *notes[]')
    b=src.index(' W(UI)',a)
    src=src[:a]+' static const char *lines[]={'+','.join(json.dumps(v[2:15]) for v in entries)+'};\n'+src[b:]
    a=src.index('   for(U i=0;i<5;i++)')
    b=src.index(' for(U i=0;i<47;i++)',a)
    src=src[:a]+'   for(U i=0;i<13;i++)H(t+4+i*2)=lines[row][i];\n }\n'+src[b:]
    # Vary BPM without changing the execution of the label or icon paths.
    src=src.replace('T(digits>50,1);','T(digits>0,1);')
    src=src.replace(' say("ready");',' __asm__ volatile(".global proof_ready\\nproof_ready: nop":::"memory");')
    f=folder/'first_page.c'
    f.write_text(src)
    elf=folder/'page.elf'
    subprocess.run([tc/'sh-elf-gcc.exe','-ml','-m4-single-only','-Wa,--isa=sh4','-O2','-g','-ffreestanding','-fno-builtin','-fno-leading-underscore','-I',P,'-nostdlib','-Wl,-T,'+str(A/'tests/core_sim.ld'),'-o',elf,A/'tests/core_start.S',f,'-lgcc'],check=True,capture_output=True)
    s=js(P.parent/'phase305/qa/arma/playlist.json')
    g=folder/'page.gdb'
    base=s['pixels']+7*336*24*2
    g.write_text((folder/'cells.gdb').read_text().split('delete breakpoints')[0]+'delete breakpoints\nbreak *proof_ready\ncontinue\ndump binary memory bmp.raw '+hex(base)+' '+hex(base+7*336*24*2)+'\ncontinue\n')
    r=subprocess.run([tc/'sh-elf-gdb.exe','-batch','-x',g,elf],cwd=folder,capture_output=True,text=True,timeout=60)
    assert 'exited normally' in r.stdout,r.stdout+r.stderr
    return np.frombuffer((folder/'bmp.raw').read_bytes(),'<u2').reshape((7,24,336))
def frame(i):
    o=0x100000+44*i
    w,h=struct.unpack_from('<HH',raw,o+4)
    return np.frombuffer(raw,'<u2',w*h,0x100000+U(raw,B+o+32)).reshape(h,w)
def h(x):return struct.unpack_from('<H',raw,x-B)[0]
def text(a,x,y,end,s,c):
    for ch in s:
        n=ord(ch)
        width=raw[0xe3c8f4+n]
        if x+width>end+1:break
        px=np.unpackbits(np.frombuffer(raw,'u1',72,U(raw,0x8e60698)-B+72*n)).reshape((24,24))[:,:width]
        a[y:y+24,x:x+width][px!=0]=c
        x+=width
def proof():
    bmp=load()
    m=U(raw,0x8dd2db8)+24*4
    a=frame(h(m+16)).copy()
    x=h(m+20)
    a[60:90,x:x+591]=frame(h(m+18))[:,:591]
    text(a,36,2,355,'NIGHT SHIFT',65535)
    text(a,560,2,665,'2 / 7',65535)
    titles=['South Pier','Before Sunrise','Electric Room','Neon District','Midnight Arcade','Signals','Slow Lights']
    for i,entry in enumerate(entries):
        c=0 if i==1 else 65535
        y=33+30*i
        px=bmp[i]
        assert (px[:,24:192]==0xf81f).all()
        for loc,s in [(265,entry[2:7]),(331,entry[7:15].strip())]:
            mask=np.full((24,336),0xf81f,'u2')
            w=sum(raw[0xe3c8f4+ord(t)] for t in s)
            text(mask,loc-w,0,loc-1,s,1)
            lo=192 if loc==265 else 265
            assert np.array_equal(mask[:,lo:loc]==1,px[:,lo:loc]!=0xf81f)
        a[y:y+24,344:680][px!=0xf81f]=px[px!=0xf81f]
        logo=frame(h(0x8e616b4+4*6+2*(i==1)))
        a[y:y+24,98:122][logo!=0xf81f]=logo[logo!=0xf81f]
        text(a,18,y,60,str(i+1).zfill(2),0xdeff)
        text(a,128,y,318,titles[i],c)
        text(a,374,y,521,entry[16:],c)
    a=a[:,:684]
    rgb=np.stack([(a>>11)*255//31,((a>>5)&63)*255//63,(a&31)*255//31],axis=-1).astype('u1')
    f=P/'qa/Playlist_312.png'
    Image.fromarray(rgb).save(f)
    (folder/'proof.json').write_text(json.dumps(dict(raw=H(raw),sha256=H(f.read_bytes()),identical_source_rows=7,compared_masks=14,hardware=False,simulated=True),indent=2))
if __name__=='__main__':proof()
