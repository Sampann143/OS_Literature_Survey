"""Synthetic trace generators (page ids 0..9999). Fixed permutations make hot-set identity the same across seeds."""
import numpy as np
NP=10000
PERM=np.random.default_rng(12345).permutation(NP)       # hot-set identity for full-footprint workloads
HOTPERM=np.random.default_rng(1).permutation(4000)      # hot pages of zipf+scan (ids 0..3999)

def zs(rng,pages,s,size):
    r=np.arange(1,len(pages)+1,dtype=float)**-s; cdf=np.cumsum(r/r.sum())
    return pages[np.minimum(np.searchsorted(cdf,rng.random(size)),len(pages)-1)]

def gen(kind,m,rng,C):
    if kind=='zipf': return zs(rng,PERM,0.9,m)
    if kind=='zs':   # 600 Zipf accesses on 4,000-page hot set alternating with 600-page sequential scan of 6,000-page cold region
        out=[];ptr=0
        while sum(len(o) for o in out)<m:
            out.append(zs(rng,HOTPERM,0.9,600)); out.append(4000+(ptr+np.arange(600))%6000); ptr=(ptr+600)%6000
        return np.concatenate(out)[:m]
    if kind=='db':   # Zipf point reads; 0.4% chance per op of a 50-199 page sequential range scan
        pts=zs(rng,PERM,0.9,m); u=rng.random(m); out=[];tot=0;i=0
        while tot<m:
            if u[i%m]<0.004:
                Ln=int(rng.integers(50,200)); st=int(rng.integers(NP)); seg=(st+np.arange(Ln))%NP
            else: seg=pts[i%m:i%m+1]
            out.append(seg); tot+=len(seg); i+=1
        return np.concatenate(out)[:m]
    if kind=='phA': return zs(rng,PERM[:5000],0.9,m)
    if kind=='phB': return zs(rng,PERM[5000:],1.1,m)
    if kind=='tenant1': return zs(rng,PERM[:2000],0.9,m)
    if kind=='tt':
        u=rng.random(m); a=zs(rng,PERM[:2000],0.9,m); b=PERM[2000:][rng.integers(0,NP-2000,m)]
        return np.where(u<0.7,a,b)
    if kind=='loopmix': # 50% cyclic loop over 1.5C pages (LRU-hostile), 50% Zipf 1.1 on a hot set
        Ln=int(1.5*C); u=rng.random(m); z=zs(rng,PERM[:5000],1.1,m); out=np.empty(m,dtype=np.int64);p=0
        for i in range(m):
            if u[i]<0.5: out[i]=5000+p%Ln; p+=1
            else: out[i]=z[i]
        return out
    raise ValueError(kind)

# scenario -> (phase A kind, phase B kind). A==B means no shift.
SCEN={'zipf':('zipf','zipf'),'zipf_scan':('zs','zs'),'db_scan':('db','db'),'two_tenant':('tt','tt'),
      'shift_hotset':('phA','phB'),'shift_pattern':('zipf','zs'),'shift_tenant':('tenant1','tt'),
      'shift_loop':('zipf','loopmix'),'shift_reverse':('zs','zipf')}

def make_trace(scen,seed,N,C):
    a,b=SCEN[scen]; rng=np.random.default_rng(seed)
    return np.concatenate([gen(a,N//2,rng,C),gen(b,N-N//2,rng,C)]).astype(np.int32)

def write_trace(path,arr):
    with open(path,'wb') as f: f.write(np.int32(len(arr)).tobytes()); f.write(np.asarray(arr,dtype=np.int32).tobytes())
