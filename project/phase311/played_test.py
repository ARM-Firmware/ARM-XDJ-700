from pathlib import Path
O307=Path(__file__).resolve().parent.parent/'phase308/safe/candidate_application.bin'
"""Exercise the actual page, internal query, and secondary column call chains."""
from regress import *
def verify():
 dest=P/'qa/played'
 dest.mkdir(exist_ok=True)
 elf=dest/'cells.elf'
 sources=[A/'tests/core_start.S',P/'played_test.c']
 r=subprocess.run([tc/'sh-elf-gcc.exe','-ml','-m4-single-only','-Wa,--isa=sh4','-O2','-g','-ffreestanding','-fno-builtin','-fno-leading-underscore','-Wall','-Wextra','-Werror','-nostdlib','-Wl,-T,'+str(A/'tests/core_sim.ld'),'-o',elf,*sources,"-lgcc"],capture_output=True,text=True)
 (dest/'compile.log').write_text(r.stdout+r.stderr);assert not r.returncode,r.stderr
 report={'hardware':False,'fixture':H(sources[1].read_bytes()),'raw':H(raw)}
 for name,file in [('control307',O307),('prior',P/'safe/candidate_application.bin'),('trial',app)]:
  g=dest/(name+'.gdb')
  g.write_text('\n'.join(['set pagination off','set confirm off','set endian little','set architecture sh4','target sim 28','load','break *0x02000000','run','restore '+file.as_posix()+' binary 0x08000000','delete breakpoints']+sys.argv[1:]+['continue','if $_isvoid($_exitcode)','info registers','x/8i $pc','end'])+'\n')
  r=subprocess.run([tc/'sh-elf-gdb.exe','-batch','-x',g,elf],capture_output=True,text=True,timeout=130)
  log=r.stdout+r.stderr
  (dest/(name+'.log')).write_text(log)
  print(log[-1700:])
  m=re.search(r'PLAYED (.*)',log)
  assert m and not r.returncode and 'exited normally' in log
  stats={k:int(v,16) for k,v in re.findall(r'(\w+)=0x(\w+)',m.group(1))}
  report[name]=dict(stats,raw=H(file.read_bytes()))
 for label in ('control307','prior','trial'):
  t=report[label]
  assert t['played']+t['regular']==10752 and not t['failures'] and not t['stale']
  assert (t['misses'],t['photo'])==((t['played'],78) if label=='control307' else (0,0))
 report.update(pages=1536,rows=10752,route_fixture=H((P/'route303.c').read_bytes()),modelled='media, history input, library, device services and key match',actual='SH4 item classifier, USB server, append, decoder')
 (dest/'result.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':verify()
