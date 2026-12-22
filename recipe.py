"""Generate the ARM 3.10 TEST recipe from three locally decoded images. Never ship the images."""
from pathlib import Path
import numpy as np,hashlib,struct,base64,gzip,json
def recipe(a,m,b):
 # Build a dictionary of non-original regions at aligned offsets.
 # Payloads are new runs or XOR changes. Borrowed ranges use real offsets.
 padded=a+bytes(len(b)-len(a))
 diff=np.flatnonzero(np.frombuffer(padded,'u1')!=np.frombuffer(b,'u1'))
 edges=np.flatnonzero((np.diff(diff)>16)&(diff[1:]<len(a)))+1
 ranges=[(int(l),int(h)+1) for l,h in zip(diff[np.r_[0,edges]],diff[np.r_[edges-1,len(diff)-1]])]
 data=[];queries=set()
 for l,h in ranges:
  if h-l>15:
   queries.update(b[i:i+16] for i in range(l,h-15))
 locations={}
 for index,buf in enumerate([m,a]):
  for k in range(0,len(buf)-15,4):
   chunk=buf[k:k+16]
   if chunk in queries:
    if chunk not in locations:locations[chunk]=[(index,k)]
    elif len(locations[chunk])<6:locations[chunk].append((index,k))
 def add(i,j):
  if i<j:data.append((0,i,j,bytes(x^y for x,y in zip(padded[i:j],b[i:j]))))
 for i,j in ranges:
  at=start=i
  while at<=j-16:
   best=0
   for idx,x in locations.get(b[at:at+16],()):
    buf=(m,a)[idx]
    length=16
    while at+length+64<=j and b[at+length:at+length+64]==buf[x+length:x+length+64]:length+=64
    while at+length<j and x+length<len(buf) and buf[x+length]==b[at+length]:length+=1
    if length>best:best=length;kind=idx+1;origin=x
   if best<24:at+=1;continue
   while at>start and origin and (m,a)[kind-1][origin-1]==b[at-1]:
    at-=1;origin-=1;best+=1
   add(start,at)
   data.append((kind,at,at+best,struct.pack('<I',origin)))
   start=at=at+best
  add(start,j)
 print('commands',len(data),'literal, mk2, 700',*[sum(j-i for k,i,j,p in data if k==mode)for mode in range(3)])
 raw=b''.join(struct.pack('<BII',k,i,j-i)+payload for k,i,j,payload in data)
 return gzip.compress(raw,compresslevel=9,mtime=0)
if __name__=='__main__':
 import sys
 if not __debug__ or len(sys.argv)!=4:raise SystemExit('recipe.py RAW_700 RAW_MK2 RAW_ARM310')
 a,m,b=[Path(s).read_bytes() for s in sys.argv[1:]]
 assert [hashlib.sha256(v).hexdigest() for v in (a,m,b)]==['1875381b56d065a2b0a97a63b64ead5ce71397c521b7a62713c5bb4a0e055939','46aaaed98179157c523cd2797ecd3223862387a8baec21c9d4dffba87a1237df','1cc7e13875dbc1f5599e9abcb46caabbb2ae6cc2e907e7df12d666778f625a28']
 result=recipe(a,m,b)
 print(len(result),hashlib.sha256(result).hexdigest())
 Path('src/recipe.js').write_text('const delta="'+base64.b64encode(result).decode()+'";\n')

