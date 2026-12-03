/* bench.c - user-space cost of scoring K candidates (5 features), float vs integer fixed-point, hot vs cold metadata.
 * Rank-only scoring (no sigmoid). Single thread. NOT a kernel/eBPF measurement. gcc -O2 -o bench bench.c -lm
 * output CSV: mode,scorer,K,run,ns_per_decision,ns_per_candidate */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <time.h>
typedef struct { uint32_t last, gap, cnt, df, nx; uint8_t sq; uint8_t pad[39]; } rec_t;   /* 64 B: one cache line per candidate */
static volatile uint64_t sink;
static inline uint32_t xs(uint32_t *s){uint32_t x=*s;x^=x<<13;x^=x>>17;x^=x<<5;return *s=x;}
static const int32_t WI[6]={-120,-60,35,48,90,0}; static const float WF[6]={-0.45f,-0.22f,0.13f,0.18f,0.33f,0.f};
static inline int32_t ilog(uint32_t x){x|=1;int c=__builtin_clz(x);return ((31-c)<<4)|(int)(((x<<c)>>27)&15);} /* ~16*log2(x) */
static double now_ns(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e9+t.tv_nsec;}
static uint32_t pick(rec_t*tab,const uint32_t*idx,uint32_t mask,uint64_t d,int K,int scorer,uint32_t now){
  uint32_t best=0;int64_t bs=INT64_MAX;float bf=1e30f;
  for(int k=0;k<K;k++){const rec_t*r=&tab[idx[(d*K+k)&mask]];
    if(scorer==0){ /* touch only: read the metadata line, no arithmetic beyond min of one field */
      int64_t s=r->last; if(s<bs){bs=s;best=k;} }
    else if(scorer==1){ float f0=logf(1.f+(float)(now-r->last)),f1=logf(1.f+(float)(r->gap?r->gap:4000)),f2=logf(1.f+(float)r->cnt);
      float f3=(float)r->df*(1.f/256.f)*exp2f(-(float)(now-r->last)*(1.f/500.f)); float s=WF[0]*f0+WF[1]*f1+WF[2]*f2+WF[3]*f3+WF[4]*(float)r->sq; if(s<bf){bf=s;best=k;} }
    else { uint32_t dt=now-r->last; uint32_t sh=dt/500; int32_t df=sh>31?0:(int32_t)(r->df>>sh);
      int32_t s=WI[0]*ilog(dt)+WI[1]*ilog(r->gap?r->gap:4000)+WI[2]*ilog(r->cnt)+WI[3]*df+WI[4]*(int32_t)r->sq; if(s<bs){bs=s;best=k;} } }
  return best;}
/* pointer-chasing candidate walk (as with a kernel eviction list): next candidate address depends on the previous load */
static uint32_t pick_chain(rec_t*tab,uint32_t start,int K,int scorer,uint32_t now){
  uint32_t best=0,cur=start;int64_t bs=INT64_MAX;float bf=1e30f;
  for(int k=0;k<K;k++){const rec_t*r=&tab[cur];uint32_t nx=r->nx;
    if(scorer==0){int64_t s=r->last;if(s<bs){bs=s;best=k;}}
    else if(scorer==1){float f0=logf(1.f+(float)(now-r->last)),f1=logf(1.f+(float)(r->gap?r->gap:4000)),f2=logf(1.f+(float)r->cnt);
      float f3=(float)r->df*(1.f/256.f)*exp2f(-(float)(now-r->last)*(1.f/500.f));float s=WF[0]*f0+WF[1]*f1+WF[2]*f2+WF[3]*f3+WF[4]*(float)r->sq;if(s<bf){bf=s;best=k;}}
    else{uint32_t dt=now-r->last;uint32_t sh=dt/500;int32_t df=sh>31?0:(int32_t)(r->df>>sh);
      int32_t s=WI[0]*ilog(dt)+WI[1]*ilog(r->gap?r->gap:4000)+WI[2]*ilog(r->cnt)+WI[3]*df+WI[4]*(int32_t)r->sq;if(s<bs){bs=s;best=k;}}
    cur=nx;}
  return best;}
static uint32_t pick_pf(rec_t*tab,const uint32_t*idx,uint32_t mask,uint64_t d,int K,uint32_t now){ /* integer scorer, all K lines prefetched first */
  for(int k=0;k<K;k++)__builtin_prefetch(&tab[idx[(d*K+k)&mask]]);
  return pick(tab,idx,mask,d,K,2,now);}
int main(void){
  struct {const char*name;size_t nrec;uint64_t dec;} modes[3]={{"hot",4096,2000000},{"cold",32u<<20,250000},{"chain",32u<<20,250000}};
  const int Ks[5]={2,4,8,16,32};const char*sn[4]={"touch","float","integer","integer+prefetch"};
  printf("mode,scorer,K,run,ns_per_decision,ns_per_candidate\n");
  for(int m=0;m<3;m++){size_t N=modes[m].nrec;rec_t*tab=aligned_alloc(64,N*sizeof(rec_t));if(!tab){fprintf(stderr,"alloc\n");return 1;}
    uint32_t s=2463534242u;for(size_t i=0;i<N;i++){tab[i].last=xs(&s)%100000;tab[i].gap=xs(&s)%3000;tab[i].cnt=1+xs(&s)%50;tab[i].df=xs(&s)%4096;tab[i].sq=xs(&s)&1;tab[i].nx=(uint32_t)(((uint64_t)i*2654435761ULL+12345ULL)%N);}
    size_t IN=(m==0)?(1u<<20):(16u<<20);uint32_t*idx=malloc(IN*4);for(size_t i=0;i<IN;i++)idx[i]=xs(&s)%N;uint32_t mask=IN-1;
    for(int sc=0;sc<4;sc++){if(sc==3&&m!=1)continue;for(int ki=0;ki<5;ki++){int K=Ks[ki];
      for(int run=0;run<7;run++){uint64_t dec=modes[m].dec;if(m==1&&K>=16)dec/=2;uint64_t acc=0;
        #define CALL(d,nw) (m==2?pick_chain(tab,idx[(d)&mask],K,sc,nw):(sc==3?pick_pf(tab,idx,mask,d,K,nw):pick(tab,idx,mask,d,K,sc,nw)))
        for(uint64_t d=0;d<1000&&d<dec;d++)acc+=CALL(d,200000);
        double t0=now_ns();for(uint64_t d=0;d<dec;d++)acc+=CALL(d,200000+(uint32_t)(d&1023));double t1=now_ns();sink=acc;
        double per=(t1-t0)/dec;printf("%s,%s,%d,%d,%.2f,%.2f\n",modes[m].name,sn[sc],K,run,per,per/K);}}}
    free(tab);free(idx);}
  return 0;}
