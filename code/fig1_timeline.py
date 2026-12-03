import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':8,'font.family':'DejaVu Sans'})
fig,ax=plt.subplots(figsize=(7.2,3.7))
lanes={'Theory / oracle':4.5,'CPU hardware caches':3.0,'Software, storage\nand CDN caches':1.5,'Linux page cache':0.0}
col=dict(zip(lanes,['#555','#c0392b','#2e6fb5','#1e8449']))
ev={'Theory / oracle':[(1966,'Bélády 1966',0.22),(2003,'ARC 2003',-0.28)],
 'CPU hardware caches':[(2011,'SHiP',0.22),(2016,'Hawkeye',0.22),(2019,'Glider',0.22),(2020.3,'Parrot',-0.28)],
 'Software, storage\nand CDN caches':[(2018,'LeCaR',0.22),(2018.8,'LHD',-0.28),(2020.2,'LRB',0.22),(2021.2,'CACHEUS',-0.28),(2022.2,'DRL',0.22),(2023.4,'MAT, HALP, S3-FIFO',0.62)],
 'Linux page cache':[(2021.3,'ML-CLOCK',0.22),(2025,'cache_ext',0.22),(2026.3,'LearnedCache\n(preprint)',-0.28)]}
X=lambda y: {1966:2007.0,2003:2008.4}.get(y,y)
for k,y0 in lanes.items():
    ax.hlines(y0,2006.0,2027.8,color='#ccc',lw=.8); ax.text(2005.7,y0,k,ha='right',va='center',fontsize=6.8,color=col[k],weight='bold')
    for y,l,off in ev[k]:
        ax.plot(X(y),y0,'o',color=col[k],ms=4.5); ax.text(X(y),y0+off,l,ha='center',va='bottom' if off>0 else 'top',fontsize=6.3,color=col[k])
ax.text(2007.7,5.3,'earlier work, not to scale',fontsize=5.5,color='#888',ha='center')
ax.set_xlim(1997.5,2028.2); ax.set_ylim(-1.1,5.5); ax.set_yticks([]); ax.set_xticks([2010,2015,2020,2025])
for s in ['left','top','right']: ax.spines[s].set_visible(False)
plt.tight_layout(); plt.savefig('figs/fig1_timeline.png',dpi=220); plt.close()
