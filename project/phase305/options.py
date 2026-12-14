"""Use native Utility open / move / cancel / accept on both added records."""
from regress import *
def check_options():
 src=V/'tests/p200_utility_integration.c'
 py=V/'tools/test_p200_utility.py'
 vals={}
 for i,label in [(22,'HOT CUE COLOR'),(23,'GATE CUE')]:
  loc=TABLE+i*52
  # GDB uses the flat cached RAM alias. Initialize the ROM values at their
  # load address exactly as the native startup copy for the shared row.
  title=U(raw,loc)
  assert title>>28==10
  vals[loc]=title&0x1fffffff
  tab=U(raw,loc+4)
  for n in (0,1):
   ptr=tab+n*4
   origptr=ptr if i==22 else ptr-0xe709f28+0x8e36fcc
   v=U(raw,origptr)
   assert v>>28==10
   vals[ptr]=v&0x1fffffff
   txt=('ON' if n else 'OFF').encode('utf-16le')+b'\0\0'
   assert raw[vals[ptr]-B:vals[ptr]-B+len(txt)]==txt
 ctest=r'''
    /* Native SLIP clones clear 512 bytes after a 30-byte header. */
    Word left[144],right[144],cells[2]={(Word)left,(Word)right};
    Word vars[2]={0x091c6000u,0x091d0ff0u};
    C(M(0x091d0ff4u),1);
    for(Word k=0;k<2;k++){
        Word r=22+k;
        Row* row=&TABLE[r];
        C(M(vars[k]),0);
        C(CALL(row,11),0);
        C(RENDER(row,cells),0);
        compare_text((Utf16*)(cells[0]+30),k?u"GATE CUE":u"HOT CUE COLOR");
        compare_text((Utf16*)(cells[1]+30),u"OFF");
        for(Word on=1;on<=2;on++){
            Word old=1-(on&1),wc=writer_calls;
            open(r);C(row->fields[4],old);
            select_value(on&1);C(row->fields[4],on&1);
            confirm(r,0);C(M(vars[k]),old);C(writer_calls,wc);
            open(r);select_value(on&1);confirm(r,1);
            C(M(vars[k]),on&1);C(writer_calls,wc+1);
            C(M(vars[1-k]),0);
            C(RENDER(row,cells),0);
            compare_text((Utf16*)(cells[1]+30),(on&1)?u"ON":u"OFF");
            C(PITCH,0);C(BPM,0);
        }
    }
'''
 translate(src,src.with_name('arm_options.c'),[('    out("P200_UTILITY checks=");',ctest+'    out("P200_UTILITY checks=");'),('columns[2][16]','columns[2][144]'),('printed[2][16]','printed[2][144]')])
 translate(py,py.with_name('arm_options.py'),[('p200_utility_integration.c','arm_options.c'),('}, fader_rom_aliases)','}, {**fader_rom_aliases, **'+repr(vals)+'})')])
 index=len(list((V/'analysis/integration').glob('hotcue*')))
 label='hotcue'+str(index)
 r=subprocess.run([sys.executable,'-B',py.with_name('arm_options.py'),'--checkpoint','full305','--label',label],cwd=V,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=170)
 (V/'options.log').write_bytes(r.stdout)
 print(label,r.stdout.decode(errors='replace')[-424:])
 assert r.returncode==0
if __name__=='__main__':check_options()
