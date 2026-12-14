"""Exercise the actual page, internal query, and secondary column call chains."""
from regress import *
def verify():
 dest=P/'qa/replay'
 dest.mkdir(exist_ok=True)
 elf=dest/'cells.elf'
 # Repeat the selection sequence at a realistic width, with no reset between moves.
 ui=(P/'real_page.c').read_text().replace('T(n,47);','T(n,13);').replace('T(len&65535,47);','T(len&65535,13);')
 src=(P/'selection.c').read_text().replace('#include "real_page.c"',ui)
 src=src.replace('?47:7','?13:7').replace("'a'+i;",'(U)(unsigned char)"Bautek, B'+chr(92)*2+'330TTO"[j];')
 src=src.replace('static void trial(', 'void extended_trial(')
 src=src[:src.index('int main(void){\n hook();')]+r"""
int main(void){
 hook();
 select_row(0,1,1,9);
 for(U cycle=0;cycle<30;cycle++){
  T(W(BANK+52),4);event(4);T(W(BANK+52),5);
  for(U j=0;j<12;j++){event(5);T(W(BANK+80),0u-3*(j+1));}
  U start=paints;
  select_row(1,2,1,9);
  if(W(BANK+52)||W(BANK+28))ghosts++;
  for(U j=0;j<5;j++)event(5);
  if(paints!=start)stray++;
  if(!baseline){T(W(BANK+52),0);T(W(BANK+28),0);}
  select_row(2,3,1,9);
  select_row(3,2,1,9);
  select_row(2,1,1,9);
  steps++;
 }
 T(started,31);T(ghosts,baseline?30:0);T(stray,baseline?30:0);
 say("WHEEL transitions=");hex(steps);say(" checks=");hex(checks);say(" failures=");hex(bad);
 say(" residual=");hex(ghosts);say(" staleDraw=");hex(stray);say("\n");
 return bad!=0;
}
"""
 (dest/'replay.c').write_text(src)
 sources=[A/'tests/core_start.S',dest/'replay.c']
 r=subprocess.run([tc/'sh-elf-gcc.exe','-I',P,'-ml','-m4-single-only','-Wa,--isa=sh4','-O2','-g','-ffreestanding','-fno-builtin','-fno-leading-underscore','-Wall','-Wextra','-Werror','-nostdlib','-Wl,-T,'+str(A/'tests/core_sim.ld'),'-o',elf,*sources,"-lgcc"],capture_output=True,text=True)
 (dest/'compile.log').write_text(r.stdout+r.stderr);assert not r.returncode,r.stderr
 report={'generator':H(Path(__file__).read_bytes()),'source':H((P/'selection.c').read_bytes()),'page':H((P/'real_page.c').read_bytes()),'hardware':False,'fixture':H(sources[1].read_bytes()),'base_fixture':H((P/'page_base.c').read_bytes()),'raw':H(raw)}
 for name,file in [('prior',P/'safe/candidate_application.bin'),('trial',app)]:
  g=dest/(name+'.gdb')
  g.write_text('\n'.join(['set pagination off','set confirm off','set endian little','set architecture sh4','target sim 28','load','break *0x02000000','run','restore '+file.as_posix()+' binary 0x08000000','delete breakpoints']+sys.argv[1:]+['continue','if $_isvoid($_exitcode)','info registers','x/8i $pc','end'])+'\n')
  r=subprocess.run([tc/'sh-elf-gdb.exe','-batch','-x',g,elf],capture_output=True,text=True,timeout=100)
  log=r.stdout+r.stderr
  (dest/(name+'.log')).write_text(log)
  print(log[-1700:])
  m=re.search(r'WHEEL (.*)',log)
  assert m
  stats={k:int(v,16) for k,v in re.findall(r'(\w+)=0x(\w+)',m.group(1))}
  report[name]=dict(stats,raw=H(file.read_bytes()))
 for n,z in [('prior',1),('trial',0)]:
  st=report[n]
  assert st['transitions']==30 and not st['failures'],st
  assert st['residual']==st['staleDraw']==30*z
 (dest/'result.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':verify()
