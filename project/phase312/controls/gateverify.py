from pathlib import Path
import subprocess as sp, json, shutil, hashlib, re
here=Path(__file__).resolve().parent
qa=here.parents[1]/'phase312'/'qa'
V=qa/'native_03f0f277ee'
J=V/'analysis/joint0'
raw=qa/'arma/candidate_application.bin'
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
raw_hash=h(raw)
assert raw_hash=='03f0f277eef9538448f154e9d9d8ae0f9f0f770f330b557b90e68745d6c8f71c'
s=(J/'touch.c').read_text()
assert h(J/'touch.c')=='078ec54ce5f1481179cc6794870852a965f4ecdb85555f60a80d9080d1aaea3d'
s=s.replace('int main(void){',(here/'gate.c').read_text()+'\nint main(void){')
s=s.replace('patch(0x08dd0128u,(U)stock_touch);','')
s=s[:s.index(' for(U trial=0;trial<2;trial++){')]+' run_gate();\n'+s[s.index(' say("TOUCH12 cases='):]
(here/'gcombined.c').write_text(s)
gcc=Path(shutil.which('sh-elf-gcc.exe'))
gdb=Path(shutil.which('sh-elf-gdb.exe'))
sources=[V/'tests/core_start.S',here/'gcombined.c',V/'tests/performance/ui_fixture.S',J/'collector_abi.S']
def run(cmd,log):
 p=sp.run(list(map(str,cmd)),cwd=here,capture_output=True,timeout=140)
 txt=(p.stdout+p.stderr).decode(errors='replace')
 (here/log).write_text(txt,encoding='utf-8')
 if p.returncode:raise RuntimeError(txt[-1800:])
 return txt
run([gcc,'-ml','-m4-single-only','-Wa,--isa=sh4','-O2','-g','-ffreestanding','-fno-builtin','-fno-leading-underscore','-Wall','-Wextra','-Werror','-Wno-unused-function','-Wno-unused-variable','-Wno-misleading-indentation','-nostdlib','-I'+str(J),'-Wl,-T,'+str(V/'tests/core_sim.ld'),'-o','gate.elf',*sources],'gcompile.log')
(here/'gate.gdb').write_text('\n'.join(['set pagination off','set confirm off','set endian little','set architecture sh4','target sim 28','load','break *0x02000000','run','restore '+raw.as_posix()+' binary 0x08000000','delete breakpoints','continue'])+'\n')
txt=run([gdb,'-batch','-x','gate.gdb','gate.elf'],'grun.log')
print(txt[-1600:])
match=re.search(r'TOUCH12 cases=(0x[0-9a-f]+) checks=(0x[0-9a-f]+) failures=(0x[0-9a-f]+)',txt)
assert match
cases,checks,failures=[int(k,16) for k in match.groups()]
assert cases==72 and failures==0
result={'raw':raw_hash,'cases':cases,'assertions':checks,'failures':failures,'slots':8,'scenarios':['normal','12 selector taps before collector','12 selector taps then collector','close while pressed','slide to bank','switch bank after release before key service','early up before first key service','selector overload, mode switch and close','busy through 32 key steps then available'],'passed':True,'hardware':False,'scope':'Real touch chain including native release, o8_kstep, o8_garm and o8_gstep on RAW. Engine, CALL, acceptance of key bits by asynchronous manager, pad-loaded predicate, collector and UI SDK simulated. Release measured at first available key step after gate active, not elapsed time.','evidence':{n:h(here/n) for n in ('gate.c','gateverify.py','gcombined.c','gate.gdb','gcompile.log','grun.log')}}
(here/'gate_report.json').write_text(json.dumps(result,indent=2))
