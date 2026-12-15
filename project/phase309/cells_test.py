"""Exercise the actual page, internal query, and secondary column call chains."""
from regress import *
def verify():
 dest=P/'qa/cells'
 dest.mkdir(exist_ok=True)
 elf=dest/'cells.elf'
 sources=[A/'tests/core_start.S',P/'cells_test.c']
 r=subprocess.run([tc/'sh-elf-gcc.exe','-ml','-m4-single-only','-Wa,--isa=sh4','-O2','-g','-ffreestanding','-fno-builtin','-fno-leading-underscore','-Wall','-Wextra','-Werror','-nostdlib','-Wl,-T,'+str(A/'tests/core_sim.ld'),'-o',elf,*sources,"-lgcc"],capture_output=True,text=True)
 (dest/'compile.log').write_text(r.stdout+r.stderr);assert not r.returncode,r.stderr
 report={'hardware':False,'fixture':H(sources[1].read_bytes()),'raw':H(raw)}
 g=dest/'cells.gdb'
 g.write_text('\n'.join(['set pagination off','set confirm off','set endian little','set architecture sh4','target sim 28','load','break *0x02000000','run','restore '+app.as_posix()+' binary 0x08000000','delete breakpoints']+sys.argv[1:]+['continue','if $_isvoid($_exitcode)','info registers','x/8i $pc','end'])+'\n')
 r=subprocess.run([tc/'sh-elf-gdb.exe','-batch','-x',g,elf],capture_output=True,text=True,timeout=40)
 log=r.stdout+r.stderr
 (dest/'candidate.log').write_text(log)
 print(log[-1700:])
 m=re.search(r'CELLS cases=0x(\w+) checks=0x(\w+) failures=0x(\w+) scroll=0x(\w+)',log)
 assert m and not r.returncode
 stats=[int(i,16) for i in m.groups()]
 report.update(dict(zip(('cases','checks','failures','marquees'),stats)))
 assert stats[0]==224 and not stats[2] and stats[3]==32
 (dest/'result.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':verify()

