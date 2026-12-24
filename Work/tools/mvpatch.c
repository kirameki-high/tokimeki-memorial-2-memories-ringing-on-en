// mvpatch STR dump FIRST N OUT.f32            write N decoded frames (planes Y, Cb, Cr as float)
// mvpatch STR patch FIRST N NEW.f32 OUT.STR   put new pictures in: only 8x8 blocks that changed by more than 1 are encoded again, in the same sectors; sound is untouched
// Compile once per picture size: clang -O2 -DDIMS='W=288,H=208,MBW=18,MBH=13,NF=6000' ... (film clips), W=320,H=192,MBW=20,MBH=12 (opening). From Dancing Summer Vacation's openenc.c.
#include "mdec.h"
int main(int c,char**v){vinit();load(v[1]);static Fr fr;static u8 b[21000],old[21000];static float F[PS],X[PS];int a=atoi(v[3]),n=atoi(v[4]);
 FILE*p=fopen(v[1],"rb");fseek(p,0,2);long ns=ftell(p)/SEC;fclose(p);
 if(!strcmp(v[2],"dump")){p=fopen(v[5],"wb");for(int t=a;t<a+n;t++){int m=gather(t,b);if(!FN[t]||dec(b,m,&fr)<0){printf("bad frame %d\n",t);return 1;}topix(&fr,F);fwrite(F,4,PS,p);}fclose(p);return 0;}
 p=fopen(v[5],"rb");int mc=0,used=0,tb=0;float worst=9;
 for(int t=a;t<a+n;t++){if(fread(X,4,PS,p)!=PS){printf("short file\n");return 1;}int sz0=gather(t,old),cap=FN[t]*CH,cc;(void)sz0;if(dec(old,cap,&fr)<0)return 1;topix(&fr,F);
  static int T[NMB][6];int any=0;for(int m=0;m<NMB;m++)for(int k=0;k<6;k++){int st;float*f=blk(F,m,k,&st);float*x=X+(f-F);T[m][k]=0;for(int y=0;y<8;y++)for(int i=0;i<8;i++)if(fabsf(f[y*st+i]-x[y*st+i])>1)T[m][k]=1;any+=T[m][k];}
  if(!any)continue;Fr base=fr;int ok=0,len=0,q0=fr.q;float dz;static float U[PS];memcpy(U,F,sizeof F);
  for(int m=0;m<NMB;m++)for(int k=0;k<6;k++)if(T[m][k]){int st;float*x=blk(X,m,k,&st);float*u=U+(x-X);for(int y=0;y<8;y++)memcpy(u+y*st,x+y*st,32);}
  for(int q1=q0;q1<q0+12&&!ok;q1++){base=fr;base.q=q1;float lim=q1==q0?-1.2f:-.3f;
  for(dz=.45f;dz>lim&&!ok;dz-=.1f){for(int m=0;m<NMB;m++)for(int k=0;k<6;k++)if(T[m][k]||q1!=q0){int st;float*s=blk(U,m,k,&st),q[64],G[64];for(int y=0;y<8;y++)for(int x=0;x<8;x++){float z=s[y*st+x];q[y*8+x]=z<0?0:z>255?255:z;}fdct(q,G);
    s16*z=base.c[m][k];int dc=lrintf(G[0]/2);z[0]=dc>511?511:dc<-511?-511:dc;for(int i=1;i<64;i++){float w=fabsf(G[ZZ[i]]*8/(QM[ZZ[i]]*q1))+(dz>0?dz:dz*.5f);int l=w<1?0:(int)w;if(l>511)l=511;z[i]=G[ZZ[i]]<0?-l:l;}}
   len=enc(&base,b,cap,&cc);ok=len>0&&hsize(len)<=cap&&cc<=22600;}}
  if(!ok){printf("frame %d does not fit\n",t);return 1;}if(dz<worst)worst=dz;if(cc>mc)mc=cc;used++;tb+=any;
  int hc=hcodes(cc),sz=hsize(len);b[0]=hc;b[1]=hc>>8;b[2]=0;b[3]=0x38;b[4]=base.q;b[5]=0;b[6]=2;b[7]=0;
  for(int k=0;k<FN[t];k++){u8*s=RAW+(long)FS[t][k]*SEC+24;s[12]=sz;s[13]=sz>>8;s[14]=sz>>16;s[15]=0;memcpy(s+20,b,8);memcpy(s+32,b+k*CH,CH);}
  printf("%d:q%d dz%.2f %d/%d  ",t,base.q,dz,sz,cap);}
 p=fopen(v[6],"wb");fwrite(RAW,SEC,ns,p);fclose(p);printf("\n%d frames changed, %d blocks, max codes %d, coarsest dz %.2f\n",used,tb,mc,worst);}
