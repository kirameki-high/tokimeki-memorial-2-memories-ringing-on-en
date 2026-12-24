// PS1 STR video (bitstream version 2): read frames from raw 2352-byte sectors, decode, encode, write back.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned u32; typedef short s16;
#ifndef DIMS
#define DIMS W=272,H=192,MBW=17,MBH=12,NF=1500   // ending movies; openenc.c sets its own
#endif
enum{DIMS,NMB=MBW*MBH,SEC=2352,CH=2016};
static const u16 VC[111][2]={{0x3,2},{0x4,4},{0x5,5},{0x6,7},{0x26,8},{0x21,8},{0xa,10},{0x1d,12},{0x18,12},{0x13,12},{0x10,12},{0x1a,13},{0x19,13},{0x18,13},{0x17,13},{0x1f,14},{0x1e,14},{0x1d,14},{0x1c,14},{0x1b,14},{0x1a,14},{0x19,14},{0x18,14},{0x17,14},{0x16,14},{0x15,14},{0x14,14},{0x13,14},{0x12,14},{0x11,14},{0x10,14},{0x18,15},{0x17,15},{0x16,15},{0x15,15},{0x14,15},{0x13,15},{0x12,15},{0x11,15},{0x10,15},
{0x3,3},{0x6,6},{0x25,8},{0xc,10},{0x1b,12},{0x16,13},{0x15,13},{0x1f,15},{0x1e,15},{0x1d,15},{0x1c,15},{0x1b,15},{0x1a,15},{0x19,15},{0x13,16},{0x12,16},{0x11,16},{0x10,16},{0x5,4},{0x4,7},{0xb,10},{0x14,12},{0x14,13},{0x7,5},{0x24,8},{0x1c,12},{0x13,13},{0x6,5},{0xf,10},{0x12,12},{0x7,6},{0x9,10},{0x12,13},{0x5,6},{0x1e,12},{0x14,16},{0x4,6},{0x15,12},{0x7,7},{0x11,12},{0x5,7},{0x11,13},{0x27,8},{0x10,13},{0x23,8},{0x1a,16},{0x22,8},{0x19,16},{0x20,8},{0x18,16},{0xe,10},{0x17,16},{0xd,10},{0x16,16},{0x8,10},{0x15,16},{0x1f,12},{0x1a,12},{0x19,12},{0x17,12},{0x16,12},{0x1f,13},{0x1e,13},{0x1d,13},{0x1c,13},{0x1b,13},{0x1f,16},{0x1e,16},{0x1d,16},{0x1c,16},{0x1b,16}};
static const int NL[32]={40,18,5,4,3,3,3,2,2,2,2,2,2,2,2,2,2,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1};
static const u8 ZZ[64]={0,1,8,16,9,2,3,10,17,24,32,25,18,11,4,5,12,19,26,33,40,48,41,34,27,20,13,6,7,14,21,28,35,42,49,56,57,50,43,36,29,22,15,23,30,37,44,51,58,59,52,45,38,31,39,46,53,60,61,54,47,55,62,63};
static const u8 QM[64]={2,16,19,22,26,27,29,34,16,16,22,24,27,29,34,37,19,22,26,27,29,34,34,38,22,22,26,27,29,34,37,40,22,26,27,29,32,35,40,48,26,27,29,32,35,40,48,58,26,27,29,34,38,46,56,69,27,29,35,38,46,56,69,83};
static struct{u8 run,lev,len;}LUT[65536]; static struct{u16 code;u8 len;}ENC[64][64]; static float CT[8][8];
static void vinit(void){int k=0;for(int r=0;r<32;r++)for(int l=1;l<=NL[r];l++,k++){int c=VC[k][0],n=VC[k][1];ENC[r][l].code=c;ENC[r][l].len=n;for(int i=0;i<1<<(16-n);i++){int p=c<<(16-n)|i;if(LUT[p].len){fprintf(stderr,"vlc clash %d\n",k);exit(1);}LUT[p].run=r;LUT[p].lev=l;LUT[p].len=n;}}
 for(int u=0;u<8;u++)for(int x=0;x<8;x++)CT[u][x]=(u?.5:.353553390593)*cos((2*x+1)*u*M_PI/16);}
// levels in zigzag order; blocks per macroblock Cr Cb Y Y Y Y, macroblocks column by column
typedef struct{int q,codes;s16 c[NMB][6][64];}Fr;
static int dec(const u8*b,int n,Fr*f){f->q=b[4]|b[5]<<8;if((b[6]|b[7]<<8)!=2)return -1;long p=64;memset(f->c,0,sizeof f->c);f->codes=0;
 #define W16(i) ((i)<n?(u32)(b[i]|b[(i)+1]<<8):0u)
 #define PEEK(k) ((((unsigned long long)W16((p>>4)*2)<<32|(unsigned long long)W16((p>>4)*2+2)<<16|W16((p>>4)*2+4))>>(48-(p&15)-(k)))&((1u<<(k))-1))
 for(int m=0;m<NMB;m++)for(int k=0;k<6;k++){s16*c=f->c[m][k];int d=PEEK(10);p+=10;c[0]=d>511?d-1024:d;f->codes++;for(int i=0;;){u32 v=PEEK(16);if(v>>14==2){p+=2;f->codes++;break;}if(v>>10==1){p+=6;v=PEEK(16);p+=16;int r=v>>10,l=v&1023;if(l>511)l-=1024;i+=r+1;if(i>63)return -2;c[i]=l;}else{if(!LUT[v].len)return -3;i+=LUT[v].run+1;if(i>63)return -4;p+=LUT[v].len;int s=PEEK(1);p++;c[i]=s?-LUT[v].lev:LUT[v].lev;}f->codes++;}}
 return (p+7)/8;}
static int enc(const Fr*f,u8*b,int cap,int*codes){long p=64;int n=0;memset(b,0,cap);long lim=(long)(cap)*8;long need=64;
 #define PUT(v,k) do{need+=k;if(need<=lim)for(int z_=(k)-1;z_>=0;z_--,p++)if((v)>>z_&1)b[(p>>4)*2+((p&8)?0:1)]|=128>>(p&7);}while(0)
 for(int m=0;m<NMB;m++)for(int k=0;k<6;k++){const s16*c=f->c[m][k];PUT((u32)(c[0]&1023),10);n++;int r=0;for(int i=1;i<64;i++){if(!c[i]){r++;continue;}int a=abs(c[i]);if(a<64&&ENC[r][a].len)PUT((u32)(ENC[r][a].code<<1|(c[i]<0)),ENC[r][a].len+1);else PUT((u32)(1<<16|r<<10|(c[i]&1023)),22);n++;r=0;}PUT(2u,2);n++;}
 PUT(0x1ffu,10);*codes=n;return need<=lim?(int)((need+7)/8):-(int)((need+7)/8);}
static int hcodes(int n){return ((n+1)/2+31)/32*32;}static int hsize(int n){return (n+3)/4*4;}
static void idct(const s16*c,int q,float*o){float F[64],t[64];for(int i=0;i<64;i++){int z=ZZ[i];F[z]=i?(float)((c[i]*QM[z]*q)/8.0):c[0]*2;}
 for(int v=0;v<8;v++)for(int x=0;x<8;x++){float s=0;for(int u=0;u<8;u++)s+=CT[u][x]*F[v*8+u];t[v*8+x]=s;}
 for(int y=0;y<8;y++)for(int x=0;x<8;x++){float s=0;for(int v=0;v<8;v++)s+=CT[v][y]*t[v*8+x];o[y*8+x]=s+128;}}
static void fdct(const float*p,float*F){float t[64];for(int y=0;y<8;y++)for(int u=0;u<8;u++){float s=0;for(int x=0;x<8;x++)s+=CT[u][x]*(p[y*8+x]-128);t[y*8+u]=s;}
 for(int v=0;v<8;v++)for(int u=0;u<8;u++){float s=0;for(int y=0;y<8;y++)s+=CT[v][y]*t[y*8+u];F[v*8+u]=s;}}
// planes: Y W*H, Cb, Cr each quarter size
enum{PS=W*H*3/2};
static float*blk(float*P,int m,int k,int*st){int x=m/MBH*16,y=m%MBH*16;if(k<2){*st=W/2;return P+W*H+(k==0?W*H/4:0)+(y/2)*(W/2)+x/2;}*st=W;k-=2;return P+(y+(k>>1)*8)*W+x+(k&1)*8;}
static void topix(const Fr*f,float*P){for(int m=0;m<NMB;m++)for(int k=0;k<6;k++){float o[64];int st;idct(f->c[m][k],f->q,o);float*d=blk(P,m,k,&st);for(int y=0;y<8;y++)for(int x=0;x<8;x++){float v=o[y*8+x];d[y*st+x]=v<0?0:v>255?255:v;}}}
// sectors
static u8*RAW;static int FS[NF][10],FN[NF];
static void load(const char*fn){FILE*p=fopen(fn,"rb");fseek(p,0,2);long n=ftell(p);rewind(p);RAW=malloc(n);fread(RAW,1,n,p);fclose(p);for(int s=0;s<n/SEC;s++){u8*d=RAW+(long)s*SEC+24;if(d[0]==0x60&&d[1]==1&&!(RAW[(long)s*SEC+18]&4)){int f=(d[8]|d[9]<<8)-1,c=d[4]|d[5]<<8;if(f<NF){FS[f][c]=s;FN[f]=d[6]|d[7]<<8;}}}}
static int gather(int f,u8*b){for(int c=0;c<FN[f];c++)memcpy(b+c*CH,RAW+(long)FS[f][c]*SEC+24+32,CH);u8*h=RAW+(long)FS[f][0]*SEC+24;return h[12]|h[13]<<8|h[14]<<16;}
