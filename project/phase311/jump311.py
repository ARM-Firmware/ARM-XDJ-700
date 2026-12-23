"""MAIN 3.11 isolated PE Beat Jump edits. Input is a 0x08000000-based RAW."""
from pathlib import Path
from hashlib import sha256
from functools import lru_cache
import tempfile, subprocess, shutil, os

HERE = Path(__file__).resolve().parent
BASE = 0x08000000
REF = HERE/'safe/candidate_application.bin'
REF_SHA = '1cc7e13875dbc1f5599e9abcb46caabbb2ae6cc2e907e7df12d666778f625a28'
BLOB_SHA = {
    'text':'6bebe019cc5176cd8f35129ad9700b6b068f92c0660d36e8d2c6e8c76c3de5dd',
    'putstub':'89fd5fcac0c860a5bc4332855b77a32371fe0990b82a88416df79b1b04c9064c',
    'getstub':'5d91d5b37225e259530bf9d812619aa6c431a8467a38d851b3c12049f7a5f914'}
def tool(short):
    bindir = Path(os.environ['SH_ELF_BIN'])
    name = 'sh-elf-'+short
    return shutil.which(name) or str(bindir/(name+'.exe'))

@lru_cache(maxsize=1)
def assemble():
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        def run(*cmd):
            return subprocess.check_output(cmd,cwd=tmp)
        run(tool('gcc'),'-ml','-m4-single-only','-Wa,--isa=sh4','-c',str(HERE/'jump311.S'),'-o','jump.o')
        if b'R_SH_' in run(tool('objdump'),'-r','jump.o'):
            raise ValueError('Relocations on absolute trampoline')
        blobs={}
        for section,digest in BLOB_SHA.items():
            run(tool('objcopy'),'-j','.'+section,'-O','binary','jump.o',section+'.code')
            blob = (Path(tmp)/(section+'.code')).read_bytes()
            if sha256(blob).hexdigest()!=digest:
                raise ValueError('Assembler mismatch on '+section)
            blobs[section] = blob
        return blobs

def edits(base):
    def check(addr,expected):
        if base[addr-BASE:addr-BASE+len(expected)]!=expected:
            raise ValueError(f'Unexpected code or nonempty reserve at {addr:08x}')
    # Existing OS timer, original snapshot limit, old producer/consumer and continuations.
    for addr,data in {
      0x08dfe342:'26d26367536121566c3443151ad5',
      0x08dfe3dc:'0c5d0e0b',
      0x091bf0c8:'8c51136007c9084008408c300e530d5d0f5713608c5107c9084090330840017140701c18248f8e02',
      0x091bf0f0:'83517031208f203b1e8f01e1',
      0x091bf138:'017a8c51c031028da3600888c08b',
      0x091bf3f8:'07e556300f89136007c9084008403c302d104e106f10136007c90840084040707603',
      0x091bf41a:'01711b1301e0'}.items():
        check(addr, bytes.fromhex(data))
    if sha256(base[0x08e032d8-BASE:0x08e0335c-BASE]).hexdigest()!='3d6e1667393eb11eeb4805a58a352df9653371d34c299dfe1764b68b2ad49f09':
        raise ValueError('Unexpected OS millisecond getter')
    check(0x091c5210,b'\xff'*0x1f0)
    b = assemble()
    if len(b['text'])>0xa0 or len(b['getstub'])!=12 or len(b['putstub'])!=12:
        raise ValueError('Invalid trampoline size')
    patches = [
        (0x091bf0c8,b['getstub'],'PE read before slot release and check elapsed time'),
        (0x091bf3f8,b'\x0b\xe5','PE capacity 12 commands with unchanged 8 per GUI service'),
        (0x091bf400,b['putstub'],'PE publish slot with monotonic timestamp'),
        (0x091c5210,b['text'],'PE guarded ring helpers and 125 ms expiration')]
    return [(addr,bytes(base[addr-BASE:addr-BASE+len(new)]),new,description) for addr,new,description in patches]

if __name__=='__main__':
    buf=bytearray(REF.read_bytes())
    assert sha256(buf).hexdigest()==REF_SHA
    for addr,old,new,name in edits(buf):
        print(f'{addr:08x} {len(new)} {name}')
        buf[addr-BASE:addr-BASE+len(old)] = new
    (HERE/'trial.bin').write_bytes(buf)
    print(sha256(buf).hexdigest())
