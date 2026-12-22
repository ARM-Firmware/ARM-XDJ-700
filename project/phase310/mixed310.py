"""Replay actual UI decoder records, modelling the hand-off from staging to front."""
from regress import *
def verify():
 dest=P/'qa/mixed'
 dest.mkdir(exist_ok=True)
 report=dict(raw=H(raw),hardware=False,modelled='copy decoder record into native row after 12 control bytes, SDK endpoints, network transport and media',fixtures={n:H((P/n).read_bytes()) for n in ('route303.c','link303.c','real_page.c','page_base.c','mixed310.py')})
 def sim(name,src,regions,done):
  elf=dest/(name+'.elf')
  source=dest/(name+'.c')
  source.write_text(src)
  subprocess.run([tc/'sh-elf-gcc.exe','-ml','-m4-single-only','-Wa,--isa=sh4','-O2','-g','-ffreestanding','-fno-builtin','-fno-leading-underscore','-I',P,'-Wall','-Wextra','-Werror','-nostdlib','-Wl,-T,'+str(A/'tests/core_sim.ld'),'-o',elf,A/'tests/core_start.S',source,"-lgcc"],check=True)
  g=dest/(name+'.gdb')
  g.write_text('\n'.join(['set pagination off','set confirm off','set endian little','set architecture sh4','target sim 28','load','break *0x02000000','run','restore '+app.as_posix()+' binary 0x08000000','delete breakpoints']+regions+['continue','if $_isvoid($_exitcode)','info registers','x/8i $pc','end']+done)+'\n')
  r=subprocess.run([tc/'sh-elf-gdb.exe','-batch','-x',g,elf],capture_output=True,text=True,timeout=40)
  log=r.stdout+r.stderr
  (dest/(name+'.log')).write_text(log)
  print(log[-490:])
  assert not r.returncode and 'exited normally' in log and 'failed ' not in log
  return log
 # Both experiments obtain a long artist from the source for the first row.
 for name in ['route','link']:
  fixture=(P/(name+'303.c')).read_text().replace('int main(void){','int orig_main(void){')
  setup='config();' if name=='route' else 'init();device=2;owner=1;'
  produce='server(7,0,16);U tab=make(7,0,0);for(U i=0;i<7;i++)if(78&(1u<<i))H(tab+8+276*i)=i%2?0x425b:0x4260;dispatch();print_page(7,0,1,1);' if name=='route' else 'show_page=1;page(7,0,0,16);'
  extra=[] if name=='route' else ['restore '+app.as_posix()+' binary 0x06000000']
  fixture+='\nint main(void){'+setup+'copy(art[0],"Extended Artist Name With Several Guest Artists");'+produce+'return bad!=0;}\n'
  stage=0xba37318+0x110c+544
  f=dest/(name+'.bin')
  sim(name,fixture,extra,['dump binary memory '+f.as_posix()+f' {hex(stage)} {hex(stage+544*7)}'])
  data=f.read_bytes()
  assert len(data)==544*7
  report[name]=H(data)
  if name=='route':first=data
  for i in range(7):
   row=data[544*i:544*(i+1)]
   n=int.from_bytes(row[28:30],'little')
   assert 16<n<=63 and row[30:30+n*2]==first[544*i+30:544*i+30+n*2]
  assert 'Extended Artist'.encode('utf-16le') in data
  trial=(P/'real_page.c').read_text().replace('int main(void){','int orig_page(void){')
  trial+="""
int main(void){
 setup();
 W(UI)=W(UI+8)=7;W(UI+4)=0;W(UI+12)=2;
 W(ST+4)=4;B(ST)=1;W(ST+24)=0;W(LINE)=~0u;
 active=front(0,1)+74;
 for(U i=0;i<7;i++){
  U t=front(i,1);
  B(t+12)=0;
  for(U j=0;j<532;j++)B(t+12+j)=B(0x04000000+544*i+j);
  T(H(t+20),7);T(H(t+42),0xe705);
  if(78&(1u<<i)){W(front(i,0)+16)=3;} H(front(i,0)+42)='X';H(front(i,0)+44)=0;
 }
 F(W(0x8dc0c70),void(*)(void))();
 T(started,1);T(W(BANK+24),active);
 for(U i=0;i<7;i++){
  U icon=widget(ROOT,H(0xe7357ceu+2*(i+7)));
  U txt=widget(ROOT,H(0xe7357eau+2*(i+7)));
  T(W(icon+36),1);T(W(txt+48),front(i,1)+74);
  U id=W(icon+68);
  T(id==0x1200+i||id==0x1207+i,1);
  if(id<0x1200||id>=0x120e)continue;
  U rec=F(0x8b29708,U(*)(U))(id);
  U buf=W(rec+12),bpm=0,key=0;
  for(U y=0;y<24;y++)for(U x=192;x<=330;x++){
   U c=H(buf+2*(336*y+x));if(c==0xf81f)continue;
   if(x<265){bpm++;T(c,i?65535:0);}else{key++;T(c!=0&&c!=65535,1);}
  }
  T(bpm>45,1);T(key>5,1);
 }
 say("BRIDGE checks=");hex(checks);say(" failures=");hex(bad);say("\\n");
 return bad!=0;
}
"""
  log=sim(name+'_show',trial,['restore '+f.as_posix()+' binary 0x04000000'],[])
  m=re.search(r'BRIDGE checks=0x(\w+) failures=0x(\w+)',log)
  assert m and int(m[2],16)==0
  report[name+'_checks']=int(m[1],16)
 (dest/'result.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':verify()
