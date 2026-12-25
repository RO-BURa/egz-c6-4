// Local search for sequences over C_6^4 of length L with no zero-sum
// subsequence of length 6.  Energy = number of 6-term zero-sum
// subsequences (terms counted by index).  Moves: replace one term.
// Usage: sa L seed iters [T0]
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#define N 1296
static short ADD[N][N], NEG[N];
static int cnt[N];
static int64_t F[7][N], Fp[7][N];
static uint64_t rs;
static inline uint64_t rnd(void){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
static int co(int x,int i){ for(int k=0;k<i;k++) x/=6; return x%6; }
static void init_tables(void){
  for(int a=0;a<N;a++){ int ng=0,m=1; for(int i=0;i<4;i++){ ng+=((6-co(a,i))%6)*m; m*=6;} NEG[a]=ng;
    for(int b=0;b<N;b++){ int s=0; m=1; for(int i=0;i<4;i++){ s+=((co(a,i)+co(b,i))%6)*m; m*=6;} ADD[a][b]=s; } }
}
static void addterm(int64_t G[7][N], int g){ // G *= (1 + z X^g)
  for(int k=6;k>=1;k--) for(int h=0;h<N;h++) G[k][ADD[h][g]] += G[k-1][h];
}
static void remterm(int64_t G[7][N], int64_t H[7][N], int g){ // H = G/(1+zX^g)
  memcpy(H[0],G[0],sizeof(int64_t)*N);
  for(int k=1;k<=6;k++) for(int h=0;h<N;h++) H[k][h] = G[k][h] - H[k-1][ADD[h][NEG[g]]];
}
int main(int argc,char**argv){
  int L=atoi(argv[1]); rs=atoll(argv[2])*2654435761ULL+12345; long iters=atol(argv[3]);
  double T=argc>4?atof(argv[4]):2.0;
  init_tables();
  for(int r=0;r<10;r++) rnd();
  int terms[200]; const char* initf = argc>5?argv[5]:NULL;
restart:
  memset(cnt,0,sizeof cnt); memset(F,0,sizeof F); F[0][0]=1;
  int nt0=0; if(initf){ FILE*fp=fopen(initf,"r"); char s[16]; int m; while(fscanf(fp,"%s %d",s,&m)==2){ int g=(s[0]-48)+6*(s[1]-48)+36*(s[2]-48)+216*(s[3]-48); for(int k=0;k<m&&nt0<L;k++){cnt[g]++; terms[nt0++]=g; addterm(F,g);} } fclose(fp);}
  for(int i=nt0;i<L;i++){ int g; do g=rnd()%N; while(cnt[g]>=5); cnt[g]++; terms[i]=g; addterm(F,g);}
  int64_t E=F[6][0], best=E;
  for(long it=0; it<iters; it++){
    int idx=rnd()%L, g=terms[idx];
    remterm(F,Fp,g);
    int64_t base=Fp[6][0]; int64_t bm=INT64_MAX; int by=-1, nt=0;
    for(int y=0;y<N;y++){ if(y==g) continue; if(cnt[y]>=5) continue;
      int64_t e=base+Fp[5][NEG[y]];
      if(e<bm){bm=e;by=y;nt=1;} else if(e==bm){ nt++; if(rnd()%nt==0) by=y; } }
    int64_t d=bm-E;
    if(d<=0 || (double)(rnd()%1000000)/1e6 < exp(-(double)d/T)){
      cnt[g]--; cnt[by]++; terms[idx]=by; memcpy(Fp,Fp,0);
      memcpy(F,Fp,sizeof F); addterm(F,by); E=F[6][0];
      if(E<best){best=E; }
      if(E==0){
        printf("FOUND L=%d it=%ld\n",L,it);
        for(int y=0;y<N;y++) if(cnt[y]){ printf("%d%d%d%d x%d\n",co(y,0),co(y,1),co(y,2),co(y,3),cnt[y]); }
        fflush(stdout); return 0; }
    }
    if(it%200000==0){ fprintf(stderr,"it=%ld E=%lld best=%lld\n",it,(long long)E,(long long)best); }
  }
  printf("NOTFOUND best=%lld\n",(long long)best); return 0;
}
