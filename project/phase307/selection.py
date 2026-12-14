"""Exercise the actual page, internal query, and secondary column call chains."""
from regress import *
def verify():
 dest=P/'qa/wheel'
 dest.mkdir(exist_ok=True)
 elf=dest/'cells.elf'
 sources=[A/'tests/core_start.S',P/'selection.c']
 r=subprocess.run([tc/'sh-elf-gcc.exe','-ml','-m4-single-only','-Wa,--isa=sh4','-O2','-g','-ffreestanding','-fno-builtin','-fno-leading-underscore','-Wall','-Wextra','-Werror','-nostdlib','-Wl,-T,'+str(A/'tests/core_sim.ld'),'-o',elf,*sources,"-lgcc"],capture_output=True,text=True)
 (dest/'compile.log').write_text(r.stdout+r.stderr);assert not r.returncode,r.stderr
 report={'page':H((P/'real_page.c').read_bytes()),'hardware':False,'fixture':H(sources[1].read_bytes()),'base_fixture':H((P/'page_base.c').read_bytes()),'raw':H(raw)}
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
  assert st['transitions']==189 and not st['failures'],st
  assert [st[k] for k in ['residual','staleDraw','moving','waiting','late','reuse']]==[147*z,126*z,98*z,49*z,294*(1-z),42*(1-z)],st
 (dest/'result.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':verify()
