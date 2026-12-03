import pandas as pd, numpy as np, json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy import stats
plt.rcParams.update({'font.size':8,'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False})
df=pd.read_csv('results/raw_runs.csv'); df['hr']=df.hits/df.n; df['hr2']=df.hits_second/(df.n/2)
T=stats.t.ppf(.975,9)
pv=lambda sc,ca,p,c='hr': df[(df.scenario==sc)&(df.cache==ca)&(df.policy==p)].sort_values('seed')[c].values
# Fig 1 timeline (swim-lane version lives in fig1_timeline.py)
exec(open('fig1_timeline.py').read())
# Fig 2: (a) hit ratio 5% ; (b) gain vs K
std=['zipf','zipf_scan','db_scan','shift_hotset','two_tenant']; lab=['Zipf','Zipf+scan','DB-scan','Hot-set\nshift','Two tenant']
pols=[('fifo','FIFO','#bbb'),('lru','LRU','#888'),('clock','CLOCK','#5aa'),('s3fifo','S3-FIFO','#e6a817'),('lfu','LFU','#b5651d'),('lrr_frozen','LR re-rank','#2e6fb5'),('opt','OPT (oracle)','#222')]
fig,(a,b)=plt.subplots(1,2,figsize=(7.2,2.8),gridspec_kw={'width_ratios':[1.5,1]}); w=0.12
for i,(p,n,c) in enumerate(pols): a.bar(np.arange(5)+(i-3)*w,[pv(s,'5%',p).mean() for s in std],w,label=n,color=c)
a.set_xticks(range(5)); a.set_xticklabels(lab); a.set_ylabel('Hit ratio (cache = 5%)'); a.legend(fontsize=5.5,ncol=4,frameon=False,loc='upper left'); a.set_ylim(0,0.95); a.set_title('(a) Mean hit ratio, 10 traces',fontsize=8)
for sc,c in [('zipf_scan','#2e6fb5'),('db_scan','#c0392b'),('zipf','#1e8449')]:
    base=pv(sc,'5%','lru'); ks=[2,4,8,16,32]; g=[];e=[]
    for k in ks:
        s=df[(df.scenario==sc)&(df.policy==f'ksweep_K{k}')].sort_values('seed'); d=(s.hr.values-base)*100; g.append(d.mean()); e.append(T*d.std(ddof=1)/np.sqrt(10))
    b.errorbar(ks,g,yerr=e,marker='o',ms=3,color=c,label=sc.replace('_','+') if sc=='zipf_scan' else sc.replace('_','-'),lw=1)
b.set_xscale('log',base=2); b.set_xlabel('Candidates scored per eviction (K)'); b.set_ylabel('Gain over LRU (pp)'); b.legend(fontsize=6,frameon=False); b.set_title('(b) Gain vs K (5% cache)',fontsize=8)
plt.tight_layout(); plt.savefig('figs/fig2_results.png',dpi=220); plt.close()
# Fig 3: G1
shifts=['shift_hotset','shift_pattern','shift_tenant','shift_loop','shift_reverse']; sl=['Hot-set','Pattern','Tenant','Loop','Reverse']
fig,axs=plt.subplots(1,2,figsize=(7.2,2.7),sharey=False)
pp=[('lrr_frozen','Frozen (A)','#2e6fb5'),('lrr_frozen_abst','Frozen+abst','#7fb3e6'),('lrr_window','Window retrain','#e6a817'),('lrr_oracleB','Oracle-B','#1e8449'),('lrr_pooled','Pooled','#8e44ad')]
for ax,ca in zip(axs,['5%','10%']):
    for i,(p,n,c) in enumerate(pp):
        v=[(pv(s,ca,p,'hr2')-pv(s,ca,'lru','hr2')).mean()*100 for s in shifts]; e=[T*(pv(s,ca,p,'hr2')-pv(s,ca,'lru','hr2')).std(ddof=1)/np.sqrt(10)*100 for s in shifts]
        ax.bar(np.arange(5)+(i-2)*0.15,v,0.15,yerr=e,color=c,label=n,error_kw={'lw':.6})
    ax.axhline(0,color='k',lw=.6); ax.set_xticks(range(5)); ax.set_xticklabels(sl); ax.set_title(f'Cache {ca}: post-shift gain over LRU (pp)',fontsize=8)
axs[0].legend(fontsize=5.8,frameon=False,ncol=2); axs[0].set_ylabel('Hit-ratio difference (pp)')
plt.tight_layout(); plt.savefig('figs/fig3_g1.png',dpi=220); plt.close()
# Fig 4: bench
b=pd.read_csv('results/bench_summary.csv'); fig,ax=plt.subplots(figsize=(7.2,2.6))
cases=[('hot','integer','Hot, integer'),('hot','float','Hot, float'),('cold','integer+prefetch','Cold, integer + prefetch'),('cold','integer','Cold (independent loads), integer'),('chain','integer','Cold pointer-chased, integer'),('cold','float','Cold, float')]
vals=[b[(b['mode']==m)&(b.scorer==s)&(b.K==8)]['median'].iloc[0] for m,s,_ in cases]
ax.barh(range(len(cases)),vals,color=['#1e8449','#7fbf7f','#9ec5e8','#2e6fb5','#c0392b','#e6a817']); ax.set_yticks(range(len(cases))); ax.set_yticklabels([c[2] for c in cases]); ax.invert_yaxis()
for i,v in enumerate(vals): ax.text(v+2,i,f'{v:.1f} ns',va='center',fontsize=7)
ax.set_xlabel('Median ns per candidate, K = 8 (7 runs)'); ax.set_xlim(0,215); plt.tight_layout(); plt.savefig('figs/fig4_bench.png',dpi=220); plt.close()
# Fig 5 pipeline
fig,ax=plt.subplots(figsize=(7.2,1.9)); ax.axis('off')
boxes=[('Application I/O','read/write/mmap',0.0,'#e8eefc'),('Page cache','address_space folios',0.2,'#e5f3ec'),('Reclaim candidates','MGLRU / cache_ext list',0.4,'#f6efe3'),('ML advisor','reuse score + abstain',0.6,'#ece8fa'),('Decision','evict / retain',0.8,'#fae6e6')]
for t,s,x,c in boxes:
    ax.add_patch(plt.Rectangle((x,0.55),0.17,0.38,fc=c,ec='#555',lw=.8)); ax.text(x+0.085,0.78,t,ha='center',fontsize=7,weight='bold'); ax.text(x+0.085,0.64,s,ha='center',fontsize=5.8)
for i in range(4): ax.annotate('',xy=(0.2*(i+1),0.74),xytext=(0.2*i+0.17,0.74),arrowprops=dict(arrowstyle='->',lw=.8))
for t,s,x,c in [('Event logging','insert/access/evict/refault',0.25,'#eef0f4'),('Offline training','time-split validation',0.55,'#eef0f4')]:
    ax.add_patch(plt.Rectangle((x,0.08),0.2,0.32,fc=c,ec='#555',lw=.8)); ax.text(x+0.1,0.27,t,ha='center',fontsize=7,weight='bold'); ax.text(x+0.1,0.15,s,ha='center',fontsize=5.8)
ax.annotate('',xy=(0.35,0.4),xytext=(0.48,0.55),arrowprops=dict(arrowstyle='->',lw=.8)); ax.annotate('',xy=(0.55,0.24),xytext=(0.45,0.24),arrowprops=dict(arrowstyle='->',lw=.8)); ax.annotate('',xy=(0.685,0.55),xytext=(0.685,0.4),arrowprops=dict(arrowstyle='->',lw=.8))
ax.text(0.5,0.0,'The baseline policy (MGLRU or default LRU) remains the fallback. Measure inference and reclaim cost, not only hit ratio.',ha='center',fontsize=6,style='italic')
ax.set_xlim(-0.02,1.0); ax.set_ylim(-0.05,1); plt.tight_layout(); plt.savefig('figs/fig5_pipeline.png',dpi=220); plt.close()
print('ok')
