"""Recompute all tables from results/raw_runs.csv. Paired differences vs LRU on the same trace, 95% t-interval (9 d.f.)."""
import pandas as pd, numpy as np, json
from scipy import stats
df=pd.read_csv('results/raw_runs.csv'); df['hr']=df.hits/df.n; df['hr2']=df.hits_second/(df.n/2); df['hr1']=df.hits_first/(df.n/2)
df['mr']=1-df.hr; df['mr2']=1-df.hr2; df['scored']=df.evictions*8/df.n
T=stats.t.ppf(0.975,9)
def pv(sc,ca,pol,col='hr'): return df[(df.scenario==sc)&(df.cache==ca)&(df.policy==pol)].sort_values('seed')[col].values
def diff(sc,ca,p1,p0,col='hr'):
    d=(pv(sc,ca,p1,col)-pv(sc,ca,p0,col))*100; return d.mean(), T*d.std(ddof=1)/np.sqrt(len(d))
std=['zipf','zipf_scan','db_scan','shift_hotset','two_tenant']; shifts=['shift_hotset','shift_pattern','shift_tenant','shift_loop','shift_reverse']
out=[]
def P(s=''): out.append(s)
P('## Table 7r. Mean hit ratio, cache = 5% of footprint (10 traces per workload)')
P('| Workload | FIFO | LRU | CLOCK | S3-FIFO | LFU | LR (wl) | LR (single) | OPT |'); P('|---|---|---|---|---|---|---|---|---|')
for sc in std:
    P('| %s | '%sc+' | '.join('%.3f'%pv(sc,'5%',p).mean() for p in ['fifo','lru','clock','s3fifo','lfu','lrr_frozen','lrr_single','opt'])+' |')
P(); P('## Table 7r-10. Mean hit ratio, cache = 10%')
P('| Workload | FIFO | LRU | CLOCK | S3-FIFO | LFU | LR (wl) | LR (single) | OPT |'); P('|---|---|---|---|---|---|---|---|---|')
for sc in std:
    P('| %s | '%sc+' | '.join('%.3f'%pv(sc,'10%',p).mean() for p in ['fifo','lru','clock','s3fifo','lfu','lrr_frozen','lrr_single','opt'])+' |')
P(); P('## Table 8r. Paired hit-ratio differences, percentage points (mean ± 95% CI over 10 traces)')
P('| Workload / cache | LR(wl)-LRU | LR(single)-LRU | LR(single+abst)-LRU | S3-FIFO - LR(wl) | LFU - LR(wl) | S3-FIFO - LRU |'); P('|---|---|---|---|---|---|---|')
for ca in ['5%','10%']:
    for sc in std:
        f=lambda a,b:'%+.2f ± %.2f'%diff(sc,ca,a,b)
        P(f'| {sc} / {ca} | '+' | '.join([f('lrr_frozen','lru'),f('lrr_single','lru'),f('lrr_single_abst','lru'),f('s3fifo','lrr_frozen'),f('lfu','lrr_frozen'),f('s3fifo','lru')])+' |')
P(); P('## Table G1. Frozen offline model across a mid-run shift (second half = after shift). Hit ratio in the second half, mean over 10 traces')
cols=['lru','s3fifo','lfu','lrr_frozen','lrr_frozen_abst','lrr_window','lrr_oracleB','lrr_pooled','opt']
for ca in ['5%','10%']:
    P(f'\n### cache {ca}'); P('| Scenario | LRU | S3-FIFO | LFU | LR frozen(A) | LR frozen+abst | LR window-retrain | LR oracle-B | LR pooled | OPT |'); P('|---|---|---|---|---|---|---|---|---|---|')
    for sc in shifts: P(f'| {sc} | '+' | '.join('%.3f'%pv(sc,ca,p,'hr2').mean() for p in cols)+' |')
P(); P('## Table G1b. Paired difference vs LRU in the second half, pp (mean ± 95% CI)')
for ca in ['5%','10%']:
    P(f'\n### cache {ca}'); P('| Scenario | frozen(A) | frozen+abst | window-retrain | oracle-B | pooled | S3-FIFO | LFU |'); P('|---|---|---|---|---|---|---|---|')
    for sc in shifts: P(f'| {sc} | '+' | '.join('%+.2f ± %.2f'%diff(sc,ca,p,'lru','hr2') for p in ['lrr_frozen','lrr_frozen_abst','lrr_window','lrr_oracleB','lrr_pooled','s3fifo','lfu'])+' |')
P(); P('## Table G1c. Same, first half (before the shift), frozen(A) vs LRU, pp')
P('| Scenario | 5% | 10% |'); P('|---|---|---|')
for sc in shifts: P(f'| {sc} | '+' | '.join('%+.2f ± %.2f'%diff(sc,ca,'lrr_frozen','lru','hr1') for ca in ['5%','10%'])+' |')
P(); P('## Table AUC. Reuse-prediction AUC on LRU-tail candidates (trace seed 0)')
P('| Scenario | cache | half | frozen(A) | oracle-B | single |'); P('|---|---|---|---|---|---|')
for r in json.load(open('results/auc.json')):
    if r['scenario'] in shifts: P(f"| {r['scenario']} | {r['cache']} | {r['half']} | {r['auc_frozenA']:.3f} | {r['auc_oracleB']:.3f} | {r['auc_single']:.3f} |")
P(); P('## Table K. Gain over LRU (pp, whole trace) versus K, 5% cache; scored candidates per reference = evictions*K/n')
P('| Workload | K | gain vs LRU, pp | scored per reference | gain per scored cand/ref |'); P('|---|---|---|---|---|')
for sc in ['zipf_scan','db_scan','zipf']:
    base=pv(sc,'5%','lru')
    for k in [2,4,8,16,32]:
        s=df[(df.scenario==sc)&(df.policy==f'ksweep_K{k}')].sort_values('seed'); g=((s.hr.values-base)*100); sr=(s.evictions*k/s.n).mean()
        P(f'| {sc} | {k} | {g.mean():+.2f} ± {T*g.std(ddof=1)/np.sqrt(len(g)):.2f} | {sr:.2f} | {g.mean()/sr:.2f} |')
P(); P('## Table F5. Abstention (margin 0.15): override rate and retained gain (frozen model vs frozen+abst), whole trace')
P('| Workload / cache | override rate | gain retained |'); P('|---|---|---|')
for ca in ['5%','10%']:
    for sc in std:
        a=df[(df.scenario==sc)&(df.cache==ca)&(df.policy=='lrr_frozen_abst')]; ov=(a.overrides/a.evictions).mean()
        g1=diff(sc,ca,'lrr_frozen','lru')[0]; g2=diff(sc,ca,'lrr_frozen_abst','lru')[0]
        P(f'| {sc} / {ca} | {ov*100:.0f}% | {g2/g1*100:.0f}% |')
P(); P('## Table BE. Break-even per-candidate scoring cost c_inf* = dm*Cmiss/(m*K), K=8, whole-trace dm; baseline = LRU and baseline = best of {S3-FIFO, LFU}')
P('| Workload / cache | m (LR) | dm vs LRU | c* @100us | c* @10us | dm vs best simple baseline | c* vs best @100us |'); P('|---|---|---|---|---|---|---|')
for ca in ['5%','10%']:
    for sc in std:
        lr=pv(sc,ca,'lrr_frozen'); lru=pv(sc,ca,'lru'); best=np.maximum(pv(sc,ca,'s3fifo'),pv(sc,ca,'lfu'))
        m=(1-lr).mean(); dm=(lr-lru).mean(); db=(lr-best).mean()
        P(f'| {sc} / {ca} | {m:.3f} | {dm:+.4f} | {max(dm,0)*100000/(m*8):.0f} ns | {max(dm,0)*10000/(m*8):.1f} ns | {db:+.4f} | {"none (negative)" if db<=0 else "%.0f ns"%(db*100000/(m*8))} |')
open('results/tables.md','w').write('\n'.join(out)); print('\n'.join(out))
