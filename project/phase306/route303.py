"""Exercise the actual page, internal query, and secondary column call chains."""
from regress import *
def verify():
 dest=P/'qa/route'
 dest.mkdir(exist_ok=True)
 elf=dest/'route.elf'
 sources=[A/'tests/core_start.S',P/'route303.c']
 r=subprocess.run([tc/'sh-elf-gcc.exe','-ml','-m4-single-only','-Wa,--isa=sh4','-O2','-g','-ffreestanding','-fno-builtin','-fno-leading-underscore','-Wall','-Wextra','-Werror','-nostdlib','-Wl,-T,'+str(A/'tests/core_sim.ld'),'-o',elf,*sources],capture_output=True,text=True)
 (dest/'compile.log').write_text(r.stdout+r.stderr);assert not r.returncode,r.stderr
 report={'hardware':False,'fixture':H(sources[1].read_bytes()),'emulated':['media records and query engine','IPC endpoints','source and list lookup','player services'],'actual':['page loop 08bbdef4','menu record expansion 08ce08cc','name resolution 08c248fa','secondary dispatch 08b9968c','kind 1 08b8f280','append 08b91dbe','all added code in target image']}
 g=dest/'route.gdb'
 g.write_text('\n'.join(['set pagination off','set confirm off','set endian little','set architecture sh4','target sim 28','load','break *0x02000000','run','restore '+app.as_posix()+' binary 0x08000000','delete breakpoints']+sys.argv[1:]+['continue','if $_isvoid($_exitcode)','info registers','x/8i $pc','end'])+'\n')
 r=subprocess.run([tc/'sh-elf-gdb.exe','-batch','-x',g,elf],capture_output=True,text=True,timeout=40)
 log=r.stdout+r.stderr
 (dest/'candidate.log').write_text(log)
 print(log[-1700:])
 m=re.search(r'ROUTE cases=0x(\w+) checks=0x(\w+) failures=0x(\w+) lookups=0x(\w+) numeric=0x(\w+) releases=0x(\w+)',log)
 assert m and not r.returncode
 stats=[int(i,16) for i in m.groups()]
 report.update(dict(zip(('cases','checks','failures','lookups','numeric','release_test'),stats)),raw=H(raw))
 report['actual']+=['normal list 08c4061e','entry 08ce0542','UI decoder 08dad77c','clear 08ce0490']
 report['emulated']+=['native heap release','P2 ROM aliases','client context filled from example rows']
 assert not stats[2] and stats[1]>44000 and 'native tables=4' in log and stats[5]==14
 (dest/'result.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':verify()
