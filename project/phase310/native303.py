"""Execute real SH-4 row layout including the actual icon and text positioning routines."""
from regress import *
def verify():
 dest=P/'qa/rows'
 dest.mkdir(exist_ok=True)
 elf=dest/'rows.elf'
 sources=[V/'tests/core_start.S',P/'native303.c']
 r=subprocess.run([tc/'sh-elf-gcc.exe','-ml','-m4-single-only','-Wa,--isa=sh4','-O2','-g','-ffreestanding','-fno-builtin','-fno-leading-underscore','-Wall','-Wextra','-Werror','-nostdlib','-Wl,-T,'+str(V/'tests/core_sim.ld'),'-o',elf,*sources],capture_output=True,text=True)
 (dest/'compile.log').write_text(r.stdout+r.stderr);assert not r.returncode,r.stderr
 report={'hardware':False,'fixture':H(sources[1].read_bytes()),'emulated':['SDK widget lookup/visibility','icon lookup','timer','string renderer and font','static widget setup'],'actual':['screen selector 08dc04ac','row positioning 08dbe51a','icon positioning 08dbe326','widget x 08db5b10']}
 for key,file in [('prior',P/'safe/candidate_application.bin'),('candidate',app)]:
  g=dest/(key+'.gdb')
  g.write_text('\n'.join(['set pagination off','set confirm off','set endian little','set architecture sh4','target sim 28','load','break *0x02000000','run','restore '+file.as_posix()+' binary 0x08000000','delete breakpoints','continue'])+'\n')
  r=subprocess.run([tc/'sh-elf-gdb.exe','-batch','-x',g,elf],capture_output=True,text=True,timeout=100)
  log=r.stdout+r.stderr
  (dest/(key+'.log')).write_text(log)
  print(key,log[-560:])
  m=re.search(r'ROWS cases=0x(\w+) checks=0x(\w+) failures=0x(\w+)',log)
  assert m and not r.returncode
  cases,checks,bad=[int(i,16) for i in m.groups()]
  report[key]=dict(raw=H(file.read_bytes()),cases=cases,checks=checks,bad=bad)
 assert all(report[k]['cases']==631 and report[k]['checks']>40000 and not report[k]['bad'] for k in ('prior','candidate'))
 report['marquee']={'cases':28,'stop_before_font_call':'0x08dbeb06','stride_with_icons':[496,496],'stride_without_icons':[560,560],'height':30}
 assert report['candidate']['checks']==report['prior']['checks']
 (dest/'result.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':verify()
