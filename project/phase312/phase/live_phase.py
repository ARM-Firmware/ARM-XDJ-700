"""Additional live-show probes for 3.12, on the released application. No device I/O."""
from pathlib import Path
import sys, random, json, hashlib, argparse
P=Path(__file__).resolve().parent
LAB=P.parents[1]/'phase312'
sys.path.insert(0,str(LAB))
import loop312 as L, check312 as D
H=lambda b:hashlib.sha256(b).hexdigest()
raw312='03f0f277eef9538448f154e9d9d8ae0f9f0f770f330b557b90e68745d6c8f71c'
raw311='cbc72831bc9e70b04723e7bbcc82744e40b2280c929d5b375de23d605e482b93'
def display(raw):
    # A successful flip must be acknowledged on the first *eligible* active
    # edge, even if a different interrupt arrives while a frame is pending.
    c=D.new(raw)
    assert D.period(c)==33 and D.credit(c)==[33]
    rng=random.Random(310)
    addr=D.LCD
    c.poke32(D.COOL,0)
    c.poke32(D.FLAG,0)
    lcd=0xd702
    due=0
    busy=0
    count=0
    first=1
    defer=0
    active=0
    intr=0
    intervals=[1,1,1,2,2,2,3,3,4,8,13]
    start=0xffffff00
    wraps=0
    for tick in range(1,12001):
        if tick==first:
            assert not due
            due=1
            base=0xe780000+0xbb800*(count&1)
            c.call(0x8d78b48,(base,))
            assert c.peek32(0xfe942430)==base and c.peek32(D.FLAG)==1
        status=(rng.getrandbits(15)&~4) | (4 if rng.randrange(5) else 0)
        if status & 4:
            active+=1
            flip=due and not busy
            if busy and due:defer+=1
            busy=int(bool(flip))
            if flip:
                lcd^=2
                due=0
                first=tick+rng.choice(intervals)
                count+=1
        else:intr+=1
        s,q,val,wait=D.one(c,status,c.peek32(D.FLAG),c.peek32(addr) if tick>1 else lcd^(2 if status&4 and busy else 0))
        assert (s,q,val,wait)==(status&~4,due,lcd,busy),(tick,s,q,val,wait,status,due,lcd,busy)
        assert c.peek32(0xfe942430)==base
        cost=rng.choice([0,5,12,16,30,31,32,33,34,35,42,76,138,313,800])
        D.delay(c,33,start,cost)
        wraps+=int(start+cost>0xffffffff)
        start=(start+max(33,cost))&0xffffffff
    return dict(irqs=12000,active=active,unrelated=intr,pending_cooldown=defer,flips=count,
                wait_decisions=12000,wraps=wraps,period_ms=33,errors=0)
def remote(raw):
    rng=random.Random(20261223)
    c=L.rig(raw)
    bad=0
    worst=0
    wrapped=0
    frames=0
    for bpm in (7200,8999,10000,11983,12400,13333,13799,14300,14301,15999,17500,20000):
        bar=(24000000+bpm//2)//bpm
        for anchor in (789,0xfffffaff):
            c.poke32(L.ST+16,anchor)
            dt=0
            for j in range(160):
                dt+=rng.choice((16,21,28,30,33,33,33,34,36,49,74,148,279,bar+1))
                c.r[8]=(anchor+dt)&L.MASK
                c.r[10]=c.r[13]=L.ST
                c.r[14]=bar
                c.writes.clear()
                L.run_until(c,0x80f9e70,0x80f9d0a)
                assert all(a==L.ST+16 or L.SP-256<=a<L.SP for a,n,v in c.writes)
                residual=(c.r[0]-dt+bar//2)%bar-bar//2
                worst=max(worst,abs(residual))
                bad+=int(bool(residual))
                frames+=1
                wrapped+=int(anchor+dt>0xffffffff)
    assert not bad
    return dict(samples=frames,after_clock_wrap=wrapped,errors=bad,largest_ms=worst)
def local(raw):
    c=L.rig(raw,True)
    cases=bad=worst=0
    for bpm in [8112,11999,12950,13999,14301,16001,18200]:
        ts=L.grid(c,384,bpm)
        for offset in (-210,0,131):
            a,v=L.analysis(c,offset)
            L.publish(c,v)
            assert c.peek32(L.PUB+24)&65535==offset&65535
            for start in [13,22,47,63]:
                for length in (32,64):
                    for i in [start,start+length-1,start,start+length-1,start+length,start+length+1,start+length+5]:
                        for delta in [0,30,ts[i+1]-ts[i]-1]:
                            p=ts[i]+offset+delta
                            bar,e=L.local(c,p,i,bpm)
                            base=i&~3
                            assert bar==ts[base+4]-ts[base]
                            err=(e-p+ts[base]+offset+bar//2)%bar-bar//2
                            cases+=1
                            bad+=int(bool(err))
                            worst=max(worst,abs(err))
    assert not bad,(bad,worst)
    return dict(positions=cases,errors=bad,largest_ms=worst)
def gridprobe(raw):
    counts=[]
    errors=[]
    trials=0
    for allocated,pool in [(True,True),(False,True),(False,False)]:
        for n in (4095,4096,4097,5000):
            c=L.rig(raw,allocated,pool)
            ts=L.grid(c,n,14000)
            a,v=L.analysis(c,0)
            if not allocated and n>4095 and H(raw) in (raw312,raw311):
                assert a==0
                counts.append(dict(entries=n,converted=0,allocated=allocated,pool=pool,unavailable=True))
                continue
            m=c.peek32(a+4)
            assert m and m<=n
            assert c.peek32(a+32+20*(m-1))==ts[m-1]
            counts.append(dict(entries=n,converted=m,allocated=allocated,pool=pool))
        for mode in ('same_address','fresh_address','changed_end'):
            for delta in (-20,25):
                c=L.rig(raw,allocated,pool)
                n=128
                ts=L.grid(c,n,14000)
                a,v=L.analysis(c,0)
                k=61
                src=L.G+(0x20000 if mode=='fresh_address' else 0)
                L.grid(c,n,14000,src)
                # Change one beat time, also adjust the two adjoining local
                # tempos. No change to first/last time except in control.
                c.poke32(src+24+16*k,ts[k]+delta)
                for j in (k-1,k):
                    interval=c.peek32(src+24+16*(j+1))-c.peek32(src+24+16*j)
                    c.poke32(src+20+16*j,(round(6000000/interval)<<16)|(1+j%4))
                if mode=='changed_end':c.poke32(src+24+16*(n-1),ts[-1]+1)
                addr,v=L.analysis(c,-15,src)
                assert v==(-15)&L.MASK
                got=c.peek32(addr+32+20*k)
                want=c.peek32(src+24+16*k)
                trials+=1
                if got!=want:
                    assert got==ts[k]
                    errors.append(dict(allocated=allocated,pool=pool,case=mode,before=ts[k],expected=want,converted=got,ms=got-want))
    return dict(cases=trials,stale=errors,limit_samples=counts)
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--raw',type=Path)
    args.add_argument('--out',default='report.json')
    opts=args.parse_args()
    assert Path(opts.out).name==opts.out
    assert H(L.raw)==raw312 and H(L.prior)==raw311
    raw=opts.raw.read_bytes() if opts.raw else L.raw
    d=dict(raw=H(raw),fixture=H(Path(__file__).read_bytes()),hardware=False,prior=raw311,
           limits='SH4 simulation only. Injected allocation, GRID, GUI costs, screen IRQs, missing LINK samples, playback positions. No RTOS/audio, USB mount or packet timing. GRID probe checks converted metadata only.')
    for f in [display,remote,local,gridprobe]:
        d[f.__name__]=t=f(raw)
        print(f.__name__,str(t)[:240],flush=True)
    d['prior_gridprobe']=gridprobe(L.prior)
    d['same_grid_behavior_311']=d['prior_gridprobe']==d['gridprobe']
    d['review_required']=bool(d['gridprobe']['stale'] or any(p['entries']!=p['converted'] and not p.get('unavailable') for p in d['gridprobe']['limit_samples']))
    (P/opts.out).write_text(json.dumps(d,indent=2))
