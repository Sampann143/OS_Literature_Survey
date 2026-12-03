"""Computes every figure quoted in the revised text directly from results/*.csv and checks measured cost against break-even."""
import pandas as pd, numpy as np, json
from scipy import stats
T=stats.t.ppf(.975,9); df=pd.read_csv('results/raw_runs.csv'); df['hr']=df.hits/df.n; df['hr2']=df.hits_second/(df.n/2)
pv=lambda sc,ca,p,c='hr': df[(df.scenario==sc)&(df.cache==ca)&(df.policy==p)].sort_values('seed')[c].values
std=['zipf','zipf_scan','db_scan','shift_hotset','two_tenant']; shifts=['shift_hotset','shift_pattern','shift_tenant','shift_loop','shift_reverse']
L=[]
def P(s=''): print(s); L.append(s)
for ca in ['5%','10%']:
    g=[(pv(s,ca,'lrr_frozen')-pv(s,ca,'lru')).mean()*100 for s in std]
    s3=[(pv(s,ca,'s3fifo')-pv(s,ca,'lrr_frozen')).mean()*100 for s in std]
    s3l=[(pv(s,ca,'s3fifo')-pv(s,ca,'lru')).mean()*100 for s in std]
    P(f'[{ca}] LR(wl)-LRU range {min(g):+.2f}..{max(g):+.2f} pp | S3-FIFO-LR range {min(s3):+.2f}..{max(s3):+.2f} pp | S3-FIFO-LRU {min(s3l):+.2f}..{max(s3l):+.2f}')
    P(f'[{ca}] CI half-widths max (LR-LRU) = {max(T*(pv(s,ca,"lrr_frozen")-pv(s,ca,"lru")).std(ddof=1)/np.sqrt(10)*100 for s in std):.2f} pp')
    # S3 vs LFU static workloads
    st=['zipf','zipf_scan','db_scan','two_tenant']; P(f'[{ca}] S3-FIFO - LFU on static workloads: '+', '.join(f'{(pv(s,ca,"s3fifo")-pv(s,ca,"lfu")).mean()*100:+.2f}' for s in st))
    P(f'[{ca}] OPT - S3-FIFO: '+', '.join(f'{s}:{(pv(s,ca,"opt")-pv(s,ca,"s3fifo")).mean()*100:.1f}' for s in std))
P('\nG1 (second half, after shift), worst/best paired diff vs LRU, pp:')
for pol in ['lrr_frozen','lrr_frozen_abst','lrr_window','lrr_oracleB','lrr_pooled','s3fifo','lfu']:
    vals=[(sc,ca,(pv(sc,ca,pol,'hr2')-pv(sc,ca,'lru','hr2')).mean()*100) for sc in shifts for ca in ['5%','10%']]
    lo=min(vals,key=lambda x:x[2]); hi=max(vals,key=lambda x:x[2]); P(f'  {pol:16s} worst {lo[2]:+.2f} ({lo[0]},{lo[1]}), best {hi[2]:+.2f} ({hi[0]},{hi[1]})')
P('\nS3-FIFO minus frozen LR after shift, pp range: '+', '.join(f'{ca}: {min((pv(s,ca,"s3fifo","hr2")-pv(s,ca,"lrr_frozen","hr2")).mean()*100 for s in shifts):.1f}..{max((pv(s,ca,"s3fifo","hr2")-pv(s,ca,"lrr_frozen","hr2")).mean()*100 for s in shifts):.1f}' for ca in ['5%','10%']))
P('Frozen LR vs oracle-B retrain, after shift, pp (positive = frozen better): '+', '.join(f'{sc}/{ca}:{(pv(sc,ca,"lrr_frozen","hr2")-pv(sc,ca,"lrr_oracleB","hr2")).mean()*100:+.2f}' for sc in shifts for ca in ['5%','10%']))
# abstention
P('\nAbstention: override rate range / retained gain range (std workloads)')
for ca in ['5%','10%']:
    ov=[];rt=[]
    for s in std:
        a=df[(df.scenario==s)&(df.cache==ca)&(df.policy=='lrr_frozen_abst')]; ov.append((a.overrides/a.evictions).mean()*100)
        g1=(pv(s,ca,'lrr_frozen')-pv(s,ca,'lru')).mean(); g2=(pv(s,ca,'lrr_frozen_abst')-pv(s,ca,'lru')).mean(); rt.append(g2/g1*100)
    P(f'  {ca}: override {min(ov):.0f}..{max(ov):.0f}% ; retained gain {min(rt):.0f}..{max(rt):.0f}%')
# AUC
A=pd.DataFrame(json.load(open('results/auc.json'))); P(f'\nAUC (frozen A) range over all rows {A.auc_frozenA.min():.3f}..{A.auc_frozenA.max():.3f}; excluding shift_loop second half {A[~((A.scenario=="shift_loop")&(A.half=="second"))].auc_frozenA.min():.3f}..{A.auc_frozenA.max():.3f}')
P(A[(A.scenario=='shift_loop')&(A.half=='second')].round(3).to_string(index=False))
# break-even vs measured
b=pd.read_csv('results/bench_summary.csv').set_index(['mode','scorer','K'])['median']
meas={'hot integer':b[('hot','integer',8)],'hot float':b[('hot','float',8)],'cold-indexed integer':b[('cold','integer',8)],'cold-indexed integer+prefetch':b[('cold','integer+prefetch',8)],'cold-chain integer':b[('chain','integer',8)],'cold float':b[('cold','float',8)]}
P('\nMeasured per-candidate cost, K=8 (ns, median of 7 runs): '+', '.join(f'{k} {v:.1f}' for k,v in meas.items()))
P('\n| Workload / cache | c* @100us (vs LRU) | pass hot-int | pass hot-float | pass cold-chain-int | c* @10us | pass hot-int | pass cold-chain-int | c* vs best simple baseline |'); P('|---|---|---|---|---|---|---|---|---|')
for ca in ['5%','10%']:
    for s in std:
        lr=pv(s,ca,'lrr_frozen'); lru=pv(s,ca,'lru'); best=np.maximum(pv(s,ca,'s3fifo'),pv(s,ca,'lfu')); m=(1-lr).mean(); dm=(lr-lru).mean(); db=(lr-best).mean()
        c100=dm*1e5/(m*8); c10=dm*1e4/(m*8); yn=lambda c,v:'yes' if v<c else 'NO'
        P(f'| {s} / {ca} | {c100:.0f} ns | {yn(c100,meas["hot integer"])} | {yn(c100,meas["hot float"])} | {yn(c100,meas["cold-chain integer"])} | {c10:.1f} ns | {yn(c10,meas["hot integer"])} | {yn(c10,meas["cold-chain integer"])} | {"none (dm<0)" if db<=0 else "%.0f ns"%(db*1e5/(m*8))} |')
open('results/verification.md','w').write('\n'.join(L))
