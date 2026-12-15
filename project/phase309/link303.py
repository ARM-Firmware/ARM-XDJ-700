"""Exercise the actual page, internal query, and secondary column call chains."""
from regress import *
def verify():
 dest=P/'qa/link'
 dest.mkdir(exist_ok=True)
 elf=dest/'link.elf'
 sources=[A/'tests/core_start.S',P/'link303.c']
 r=subprocess.run([tc/'sh-elf-gcc.exe','-ml','-m4-single-only','-Wa,--isa=sh4','-O2','-g','-ffreestanding','-fno-builtin','-fno-leading-underscore','-Wall','-Wextra','-Werror','-nostdlib','-Wl,-T,'+str(A/'tests/core_sim.ld'),'-o',elf,*sources,"-lgcc"],capture_output=True,text=True)
 (dest/'compile.log').write_text(r.stdout+r.stderr);assert not r.returncode,r.stderr
 report={'hardware':False,'fixture':H(sources[1].read_bytes()),'emulated':['media records and query engine','IPC endpoints','source and list lookup','player services'],'actual':['page loop 08bbdef4','menu record expansion 08ce08cc','name resolution 08c248fa','secondary dispatch 08b9968c','kind 1 08b8f280','append 08b91dbe','all added code in target image']}
 g=dest/'link.gdb'
 g.write_text('\n'.join(['set pagination off','set confirm off','set endian little','set architecture sh4','target sim 28','load','break *0x02000000','run','restore '+app.as_posix()+' binary 0x08000000', 'restore '+app.as_posix()+' binary 0x06000000', 'restore '+(P.parent/'phase302/qa/arma/candidate_application.bin').as_posix()+' binary 0x04000000','delete breakpoints']+sys.argv[1:]+['continue','if $_isvoid($_exitcode)','info registers','x/8i $pc','end'])+'\n')
 r=subprocess.run([tc/'sh-elf-gdb.exe','-batch','-x',g,elf],capture_output=True,text=True,timeout=40)
 log=r.stdout+r.stderr
 (dest/'candidate.log').write_text(log)
 print(log[-1700:])
 m=re.search(r'LINK pages=0x(\w+) checks=0x(\w+) failures=0x(\w+) requests=0x(\w+) replies=0x(\w+) rows=0x(\w+) alloc=0x(\w+) freed=0x(\w+) peak=0x(\w+) bytes=0x(\w+)',log)
 assert m and not r.returncode
 stats=[int(i,16) for i in m.groups()]
 report.update(dict(zip(('pages','checks','failures','requests','replies','rows','alloc','freed','peak','primitive_bytes'),stats)),raw=H(raw))
 report['actual']+=['normal table 08b95f80','paired table 08b8ec34','UI decoder 08dad77c','clear 08ce0490','outgoing 08b742b4','response 08bbdb40','send 08bd3234','types 08ba3cb4','serializer 08ba3514','parser 08ba2eac','delivery 08b74474']
 report['emulated']+=['memory pools','P2 ROM aliases','typed scalar and text I/O in RAM, no physical Ethernet']
 report['usb_fixture']=H((P/'route303.c').read_bytes())
 report['prior']=H((P.parent/'phase302/qa/arma/candidate_application.bin').read_bytes())
 assert report['prior']=='9f4d7c1c1adba9257a759b4d1eddc25683f5b85f0c424dd9449ecf277adaa845'
 for key in ('GUARDS','SCENARIOS'):
  line=next(t for t in log.splitlines() if t.startswith(key+' '))
  report[key.lower()]={k:int(v,16) for k,v in re.findall(r'(\w+)=0x(\w+)',line)}
 assert report['guards']==dict(tested=1320,marked=144,heap_names=49)
 assert report['scenarios']==dict(pairs=12,mixed=4,fallback=29,enriched=774,warm=140,name_reads=0,missing=1,allocation_fallback=1)
 assert stats[0]==185 and stats[1]>=360000 and stats[5]==803 and stats[4]==2*stats[0]+stats[5]
 assert 'exited normally' in log
 print(stats)
 assert not stats[2] and stats[3]==stats[0] and stats[6]==stats[7]
 (dest/'result.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':verify()

