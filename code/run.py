"""Experiment driver: generates traces, trains logistic-regression advisors, runs the C simulator, writes raw results.
Usage: python3 run.py [--quick]   (full run: 10 traces/scenario/cache size)"""
import sys,os,subprocess,json,csv,time,numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from gen import *
SIM=os.path.join(os.path.dirname(os.path.abspath(__file__)),'sim'); N=100000; K=8; MARGIN=0.15; WIN=10000
NTR=3 if '--quick' in sys.argv else 10
OUT='results'; os.makedirs(OUT,exist_ok=True); TMP='/tmp/simwork'; os.makedirs(TMP,exist_ok=True)
SIZES={'5%':500,'10%':1000}

def sim(trace,C,S,pol,K=K,margin=0.0,sw=2**30,dump='-',wA=None,wB=None):
    args=[SIM,trace,str(C),str(S),pol,str(K),str(margin),str(sw),dump]
    if wA is not None: args+= ['%.9g'%x for x in wA]
    if wB is not None: args+= ['%.9g'%x for x in wB]
    o=subprocess.run(args,capture_output=True,text=True,check=True).stdout.split(); return [int(x) for x in o]

def dump_samples(arr,C,tag):
    p=f'{TMP}/{tag}.bin'; write_trace(p,arr); d=f'{TMP}/{tag}.dmp'
    sim(p,C,len(arr),'dump',K=K,dump=d); x=np.fromfile(d,dtype=np.float32).reshape(-1,7); os.remove(d); os.remove(p); return x

def fit(X,y):
    mu=X.mean(0); sd=X.std(0)+1e-9; m=LogisticRegression(max_iter=1000,C=1.0).fit((X-mu)/sd,y)
    w=m.coef_[0]/sd; b=m.intercept_[0]-np.sum(m.coef_[0]*mu/sd); return [float(x) for x in w]+[float(b)]

def train(arr,C,tag):
    s=dump_samples(arr,C,tag); 
    if len(s)>400000: s=s[np.random.default_rng(0).choice(len(s),400000,replace=False)]
    return fit(s[:,:5],s[:,5])

def auc(w,s):
    z=s[:,:5]@np.array(w[:5])+w[5]; y=s[:,5]
    return float(roc_auc_score(y,z)) if 0<y.mean()<1 else float('nan')

rows=[]; models={}; aucs=[]
t0=time.time()
for sname,C in SIZES.items():
    # models: 'single' trained on zipf+scan; per-scenario phase-A / phase-B models (training seeds 1000+, disjoint from test seeds 0..9)
    w_single=train(gen('zs',N,np.random.default_rng(1001),C),C,f'single{C}')
    for scen,(a,b) in SCEN.items():
        shift=(a!=b)
        wA=train(gen(a,N,np.random.default_rng(1002),C),C,f'A_{scen}{C}')
        wB=train(gen(b,N,np.random.default_rng(1003),C),C,f'B_{scen}{C}') if shift else wA
        wP=None
        if shift:
            XA=dump_samples(gen(a,N,np.random.default_rng(1002),C),C,'pa'); XB=dump_samples(gen(b,N,np.random.default_rng(1003),C),C,'pb')
            Xp=np.vstack([XA[:,:6],XB[:,:6]]); wP=fit(Xp[:,:5],Xp[:,5])
        models[f'{scen}|{sname}']={'frozenA':wA,'oracleB':wB,'single':w_single,'pooled':wP}
        for seed in range(NTR):
            tr=make_trace(scen,seed,N,C); S=N//2; p=f'{TMP}/t.bin'; write_trace(p,tr)
            def add(pol,res,extra=''):
                rows.append(dict(scenario=scen,cache=sname,C=C,seed=seed,policy=pol,hits=res[1],hits_first=res[2],hits_second=res[3],n=res[0],evictions=res[4],overrides=res[5]))
            for pol in ['fifo','lru','clock','s3fifo','lfu','opt']: add(pol,sim(p,C,S,pol))
            add('lrr_frozen',sim(p,C,S,'lrr',wA=wA)); add('lrr_frozen_abst',sim(p,C,S,'lrr',margin=MARGIN,wA=wA))
            add('lrr_single',sim(p,C,S,'lrr',wA=w_single)); add('lrr_single_abst',sim(p,C,S,'lrr',margin=MARGIN,wA=w_single))
            if shift:
                add('lrr_oracleB',sim(p,C,S,'lrr',sw=S,wA=wA,wB=wB))          # clairvoyant switch to a model trained on phase B at the shift
                add('lrr_pooled',sim(p,C,S,'lrr',wA=wP))                      # one model trained on both phases
                pre=f'{TMP}/pre.bin'; write_trace(pre,tr[S:S+WIN]); dd=f'{TMP}/pre.dmp'
                sim(pre,C,WIN,'dump',K=K,dump=dd); xs=np.fromfile(dd,dtype=np.float32).reshape(-1,7); wW=fit(xs[:,:5],xs[:,5])
                add('lrr_window',sim(p,C,S,'lrr',sw=S+WIN,wA=wA,wB=wW))        # retrain on the first 10k refs after the shift, apply afterwards
            if seed==0:   # prediction quality (AUC) of frozen vs oracle models on LRU-tail candidates, per half
                xs=dump_samples(tr,C,'auc')
                for half,mask in (('first',xs[:,6]<S),('second',xs[:,6]>=S)):
                    aucs.append(dict(scenario=scen,cache=sname,half=half,auc_frozenA=auc(wA,xs[mask]),auc_oracleB=auc(wB,xs[mask]),auc_single=auc(w_single,xs[mask])))
        print(f'{sname} {scen} done {time.time()-t0:.0f}s',flush=True)
    # K sweep (frozen model, 5% only)
    if sname=='5%':
        for scen in ['zipf_scan','db_scan','zipf']:
            wA=models[f'{scen}|{sname}']['frozenA']
            for seed in range(NTR):
                tr=make_trace(scen,seed,N,C); p=f'{TMP}/t.bin'; write_trace(p,tr); S=N//2
                lru=sim(p,C,S,'lru')
                for Kc in [2,4,8,16,32]:
                    r=sim(p,C,S,'lrr',K=Kc,wA=wA); rows.append(dict(scenario=scen,cache=sname,C=C,seed=seed,policy=f'ksweep_K{Kc}',hits=r[1],hits_first=r[2],hits_second=r[3],n=r[0],evictions=r[4],overrides=r[5]))
with open(f'{OUT}/raw_runs.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
json.dump(models,open(f'{OUT}/models.json','w'),indent=1); json.dump(aucs,open(f'{OUT}/auc.json','w'),indent=1)
print('total runs',len(rows),'time',time.time()-t0)
