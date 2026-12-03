/* sim.c - trace-driven page-cache simulator (user space). One folio = one page, no dirty/writeback state.
 * usage: sim trace.bin C S policy [K margin switch_at dumpfile wA[6] wB[6]]
 * policies: fifo lru clock s3fifo lfu opt lrr dump
 * output: n hits hits_first(<S) hits_second(>=S) evictions overrides
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define NP 10000
#define NF 5
#define INF 0x3fffffff
static int n, *tr, *nxt; static char *hitv; static int C;
static int res[NP];
static void p_fifo(void){int *q=malloc(sizeof(int)*C),h=0,sz=0;memset(res,0,sizeof res);
 for(int t=0;t<n;t++){int p=tr[t];if(res[p])hitv[t]=1;else{if(sz==C){int v=q[h];res[v]=0;h=(h+1)%C;sz--;}q[(h+sz)%C]=p;sz++;res[p]=1;}}free(q);}
/* LRU list: up = toward MRU, dn = toward LRU */
static int up[NP],dn[NP],head=-1,tail=-1;
static void l_unlink(int p){if(up[p]>=0)dn[up[p]]=dn[p];else head=dn[p];if(dn[p]>=0)up[dn[p]]=up[p];else tail=up[p];}
static void l_push(int p){up[p]=-1;dn[p]=head;if(head>=0)up[head]=p;head=p;if(tail<0)tail=p;}
static void p_lru(void){int sz=0;memset(res,0,sizeof res);head=tail=-1;
 for(int t=0;t<n;t++){int p=tr[t];if(res[p]){hitv[t]=1;l_unlink(p);l_push(p);}else{if(sz==C){int v=tail;l_unlink(v);res[v]=0;sz--;}l_push(p);res[p]=1;sz++;}}}
static void p_clock(void){int *fr=malloc(sizeof(int)*C);char *rb=calloc(C,1);int pos[NP];for(int i=0;i<NP;i++)pos[i]=-1;int filled=0,hand=0;
 for(int t=0;t<n;t++){int p=tr[t];if(pos[p]>=0){hitv[t]=1;rb[pos[p]]=1;}else if(filled<C){fr[filled]=p;rb[filled]=0;pos[p]=filled++;}
  else{while(rb[hand]){rb[hand]=0;hand=(hand+1)%C;}pos[fr[hand]]=-1;fr[hand]=p;rb[hand]=0;pos[p]=hand;hand=(hand+1)%C;}}free(fr);free(rb);}
/* S3-FIFO: small 10%, ghost = main size, freq cap 3 */
static int *sq,*mq,sh,ss,mh,ms,L,Ssz,Mcap,*gv,*gs,gh,gsz,GC,gctr;static int loc[NP],fq[NP],gstamp[NP];
static void push_s(int p){sq[(sh+ss)%L]=p;ss++;loc[p]=1;}
static void push_m(int p){mq[(mh+ms)%L]=p;ms++;loc[p]=2;}
static int pop_s(void){int v=sq[sh];sh=(sh+1)%L;ss--;return v;}
static int pop_m(void){int v=mq[mh];mh=(mh+1)%L;ms--;return v;}
static void ghost_add(int v){if(gsz==GC){int u=gv[gh],st=gs[gh];if(gstamp[u]==st)gstamp[u]=0;gh=(gh+1)%GC;gsz--;}
 gv[(gh+gsz)%GC]=v;gs[(gh+gsz)%GC]=++gctr;gstamp[v]=gctr;gsz++;}
static void evict_m(void){for(;;){int v=pop_m();if(fq[v]>0){fq[v]--;push_m(v);}else{loc[v]=0;fq[v]=0;return;}}}
static void evict_s(void){while(ss>0){int v=pop_s();if(fq[v]>1){push_m(v);if(ms>Mcap){evict_m();return;}}else{loc[v]=0;fq[v]=0;ghost_add(v);return;}}evict_m();}
static void p_s3(void){Ssz=C/10>1?C/10:1;Mcap=C-Ssz;L=C+4;GC=Mcap;sq=malloc(sizeof(int)*L);mq=malloc(sizeof(int)*L);gv=malloc(sizeof(int)*GC);gs=malloc(sizeof(int)*GC);
 sh=ss=mh=ms=gh=gsz=gctr=0;memset(loc,0,sizeof loc);memset(fq,0,sizeof fq);memset(gstamp,0,sizeof gstamp);
 for(int t=0;t<n;t++){int p=tr[t];if(loc[p]){hitv[t]=1;if(fq[p]<3)fq[p]++;continue;}
  if(ss+ms>=C){if(ms==0)evict_s();else if(ss>=Ssz)evict_s();else evict_m();}
  fq[p]=0;if(gstamp[p]){gstamp[p]=0;push_m(p);}else push_s(p);}
 free(sq);free(mq);free(gv);free(gs);}
static void p_lfu(void){int *r=malloc(sizeof(int)*C),sz=0;int cnt[NP],lu[NP];memset(res,0,sizeof res);
 for(int t=0;t<n;t++){int p=tr[t];if(res[p]){hitv[t]=1;cnt[p]++;lu[p]=t;continue;}
  if(sz==C){int bi=0;for(int i=1;i<sz;i++){int a=r[i],b=r[bi];if(cnt[a]<cnt[b]||(cnt[a]==cnt[b]&&lu[a]<lu[b]))bi=i;}res[r[bi]]=0;r[bi]=p;}else r[sz++]=p;
  res[p]=1;cnt[p]=1;lu[p]=t;}free(r);}
static void p_opt(void){int *r=malloc(sizeof(int)*C),sz=0;int nu[NP];memset(res,0,sizeof res);
 for(int t=0;t<n;t++){int p=tr[t];if(res[p]){hitv[t]=1;nu[p]=nxt[t];continue;}
  if(sz==C){int bi=0;for(int i=1;i<sz;i++)if(nu[r[i]]>nu[r[bi]])bi=i;res[r[bi]]=0;r[bi]=p;}else r[sz++]=p;
  res[p]=1;nu[p]=nxt[t];}free(r);}
/* learned re-ranker over the K LRU-tail candidates; metadata persists after eviction (shadow-entry analogue) */
static int last[NP],gap[NP],cnt_[NP],tdf[NP],nu_[NP];static double df[NP];static char sqf[NP];
static long evictions,overrides;
static double sc(const double*w,int p,int now,int H){double f[NF];
 f[0]=log(1.0+now-last[p]);f[1]=log(1.0+(gap[p]?gap[p]:H));f[2]=log(1.0+cnt_[p]);f[3]=df[p]*exp2(-(double)(now-tdf[p])/500.0);f[4]=sqf[p];
 double z=w[5];for(int i=0;i<NF;i++)z+=w[i]*f[i];return 1.0/(1.0+exp(-z));}
static void p_lrr(int K,double margin,int sw,const double*wA,const double*wB,FILE*dump,int dumpmode){
 int sz=0,H=2*C;memset(res,0,sizeof res);head=tail=-1;for(int i=0;i<NP;i++){last[i]=-1;gap[i]=0;cnt_[i]=0;df[i]=0;tdf[i]=0;sqf[i]=0;nu_[i]=INF;}
 for(int t=0;t<n;t++){int p=tr[t];
  if(res[p]){hitv[t]=1;l_unlink(p);l_push(p);}
  else{if(sz==C){int v=tail;
    if(dump||dumpmode){int c=tail;for(int k=0;k<K&&c>=0;k++,c=up[c]){float rec[NF+2];
      rec[0]=log(1.0+t-last[c]);rec[1]=log(1.0+(gap[c]?gap[c]:H));rec[2]=log(1.0+cnt_[c]);rec[3]=df[c]*exp2(-(double)(t-tdf[c])/500.0);rec[4]=sqf[c];
      rec[5]=(nu_[c]-t<=H)?1.f:0.f;rec[6]=(float)t;if(dump)fwrite(rec,sizeof rec,1,dump);}}
    if(!dumpmode){const double*w=(t<sw)?wA:wB;double best=2.0,st=0;int c=tail;
      for(int k=0;k<K&&c>=0;k++,c=up[c]){double s=sc(w,c,t,H);if(k==0)st=s;if(s<best){best=s;v=c;}}
      if(margin>0&&v!=tail&&(st-best)<margin)v=tail;
      evictions++;if(v!=tail)overrides++;}
    else evictions++;
    l_unlink(v);res[v]=0;sz--;}
   l_push(p);res[p]=1;sz++;}
  /* metadata update for every access (hit or miss) */
  gap[p]=(last[p]>=0)?t-last[p]:0;cnt_[p]++;df[p]=df[p]*exp2(-(double)(t-tdf[p])/500.0)+1.0;tdf[p]=t;last[p]=t;sqf[p]=(t>0&&p==tr[t-1]+1);nu_[p]=nxt[t];}}
int main(int argc,char**argv){if(argc<5){fprintf(stderr,"usage\n");return 1;}
 FILE*f=fopen(argv[1],"rb");if(!f){perror("trace");return 1;}if(fread(&n,4,1,f)!=1)return 1;tr=malloc(4*n);if((int)fread(tr,4,n,f)!=n)return 1;fclose(f);
 C=atoi(argv[2]);int S=atoi(argv[3]);const char*pol=argv[4];nxt=malloc(4*n);hitv=calloc(n,1);
 {int ls[NP];for(int i=0;i<NP;i++)ls[i]=INF;for(int t=n-1;t>=0;t--){nxt[t]=ls[tr[t]];ls[tr[t]]=t;}}
 int K=8;double margin=0;int sw=INF;FILE*dump=NULL;double wA[6]={0},wB[6]={0};
 if(argc>5)K=atoi(argv[5]);if(argc>6)margin=atof(argv[6]);if(argc>7)sw=atoi(argv[7]);
 if(argc>8&&strcmp(argv[8],"-")){dump=fopen(argv[8],"wb");}
 for(int i=0;i<6;i++){if(argc>9+i)wA[i]=atof(argv[9+i]);wB[i]=wA[i];}
 if(argc>15)for(int i=0;i<6;i++)wB[i]=atof(argv[15+i]);
 if(!strcmp(pol,"fifo"))p_fifo();else if(!strcmp(pol,"lru"))p_lru();else if(!strcmp(pol,"clock"))p_clock();else if(!strcmp(pol,"s3fifo"))p_s3();
 else if(!strcmp(pol,"lfu"))p_lfu();else if(!strcmp(pol,"opt"))p_opt();else if(!strcmp(pol,"lrr"))p_lrr(K,margin,sw,wA,wB,dump,0);
 else if(!strcmp(pol,"dump"))p_lrr(K,0,sw,wA,wB,dump,1);else{fprintf(stderr,"bad policy\n");return 1;}
 if(dump)fclose(dump);
 long h=0,h1=0,h2=0;for(int t=0;t<n;t++)if(hitv[t]){h++;if(t<S)h1++;else h2++;}
 printf("%d %ld %ld %ld %ld %ld\n",n,h,h1,h2,evictions,overrides);return 0;}
