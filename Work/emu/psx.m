// Windowless driver for OpenEmu's own Mednafen core. Commands on argv: load=F save=F run=N tap=BTN[:hold[:after]] shot=F disc=N mash=BTN:count:hold:after
#import <Cocoa/Cocoa.h>
#import <objc/runtime.h>
#import <objc/message.h>
#import <dlfcn.h>
typedef struct{int w,h;}Sz; typedef struct{int x,y;Sz s;}Rc;
@interface NSObject(C)
-(void)setSystemIdentifier:(id)x;-(void)setSystemRegion:(id)x;-(BOOL)loadFileAtPath:(id)p error:(NSError**)e;-(void)setupEmulation;-(void)executeFrame;
-(const void*)getVideoBufferWithHint:(void*)h;-(Sz)bufferSize;-(Rc)screenRect;-(unsigned)pixelFormat;-(unsigned)pixelType;-(NSInteger)bytesPerRow;
-(NSData*)serializeStateWithError:(NSError**)e;-(BOOL)deserializeState:(NSData*)d withError:(NSError**)e;-(void)setDisc:(NSUInteger)n;
-(void)didPushPSXButton:(int)b forPlayer:(NSUInteger)p;-(void)didReleasePSXButton:(int)b forPlayer:(NSUInteger)p;-(id)ringBufferAtIndex:(NSUInteger)i;
@end
static NSString*sup,*bios;static id sp(id s,SEL c){return sup;}static id bp(id s,SEL c){return bios;}
static id core;static uint8_t*buf;
static uint8_t*ram;
#define G8(a) ram[(a)&0x1fffff]
#define G16(a) (*(int16_t*)(ram+((a)&0x1fffff)))
static void tap(int,int,int);static void shot(NSString*);static int btn(NSString*);
// explore also looks at the text buffer after every frame: lines that pass by themselves in under 20 frames are missed otherwise. PREFIX_f.txt gets each different line that stood for 2 frames
static FILE*ff_=nil;static NSMutableSet*fs_;static int got(const char*);
static void look(void){static char a[3][256];for(int i=0;i<3;i++){char*r=(char*)&G8(0x80092640+i*256);if(!r[0]||r[255]){a[i][0]=0;continue;}if(!strcmp(a[i],r)){NSData*d=[NSData dataWithBytes:r length:strlen(r)];if(![fs_ containsObject:d]){[fs_ addObject:d];fprintf(ff_,"%s\n",r);}}else strcpy(a[i],r);}}
static void run(int n){while(n-->0)@autoreleasepool{[core executeFrame];if(ff_)look();}}
// the core opens the drive, then inserts the disc on the main queue 1 s later
static char*askdisc(char*s){char*q=strstr(s,"\x82\x63\x82\x68\x82\x72\x82\x62\x81\x40\x82");return q?q:strstr(s,"DISC ");}
static int askn(char*q){return q[0]=='D'?q[5]-'0':(uint8_t)q[11]-0x4f;}
static void setdisc(int d){[core setDisc:d];run(60);CFRunLoopRunInMode(kCFRunLoopDefaultMode,1.5,false);run(300);}
static int btn(NSString*n){NSArray*a=@[@"up",@"down",@"left",@"right",@"triangle",@"circle",@"cross",@"square",@"l1",@"l2",@"l3",@"r1",@"r2",@"r3",@"start",@"select"];NSUInteger i=[a indexOfObject:n];if(i==NSNotFound){NSLog(@"bad button %@",n);exit(2);}return(int)i;}
static void tap(int b,int h,int a){[core didPushPSXButton:b forPlayer:1];run(h);[core didReleasePSXButton:b forPlayer:1];run(a);}
static void shot(NSString*f){Rc r=[core screenRect];Sz z=[core bufferSize];long row=z.w*4;const uint8_t*p=buf;
 NSBitmapImageRep*b=[[NSBitmapImageRep alloc]initWithBitmapDataPlanes:0 pixelsWide:r.s.w pixelsHigh:r.s.h bitsPerSample:8 samplesPerPixel:3 hasAlpha:NO isPlanar:NO colorSpaceName:NSDeviceRGBColorSpace bytesPerRow:r.s.w*3 bitsPerPixel:24];uint8_t*q=[b bitmapData];
 for(int y=0;y<r.s.h;y++)for(int x=0;x<r.s.w;x++){const uint8_t*s=p+(y+r.y)*row+(x+r.x)*4;uint8_t*d=q+(y*r.s.w+x)*3;d[0]=s[2];d[1]=s[1];d[2]=s[0];}
 [[b representationUsingType:NSBitmapImageFileTypePNG properties:@{}]writeToFile:f atomically:YES];printf("shot %s %dx%d buf %dx%d\n",[f UTF8String],r.s.w,r.s.h,z.w,z.h);}
// press Circle through the story, log every new text page, pick choices at random, stop when nothing changes for `idle` frames
static void autoplay(int frames,int seed,int idle,NSString*pre,int every){srand(seed);char last[768]={0};int still=0,page=0,nch=0;FILE*f=fopen([[pre stringByAppendingString:@".txt"]UTF8String],"a");
 for(int t=0;t<frames;t+=20){@autoreleasepool{int nc=G16(0x8008f328);
  if(nc>1){run(20);nch++;if(nch<=12)shot([NSString stringWithFormat:@"%@_c%02d.png",pre,nch]);fprintf(f,"[choice of %d]\n",nc);int d=rand()%nc;if(strstr((char*)&G8(0x80092640),"Continue the game"))d=0;while(d--)tap(btn(@"down"),4,10);t+=40;}
  tap(btn(@"circle"),4,16);char*r=(char*)&G8(0x80092640);
  static int disc=1;char*q=0;for(int i=0;i<3&&!q;i++)q=askdisc(r+i*256);
  if(q){int d=askn(q);if(d!=disc&&d>0&&d<3){printf("%s swap to disc %d\n",[pre UTF8String],d);setdisc(d);disc=d;}}
  if(memcmp(last,r,768)){memcpy(last,r,768);still=0;if(r[0]){page++;for(int i=0;i<3;i++)if(r[i*256])fprintf(f,"%s\n",r+i*256);if(every&&page%every==0)shot([NSString stringWithFormat:@"%@_%03d.png",pre,page]);}}
  else if((still+=20)>=idle){shot([pre stringByAppendingString:@"_stop.png"]);fprintf(f,"[stopped]\n");break;}}}
 fclose(f);printf("%s pages %d choices %d\n",[pre UTF8String],page,nch);}
// explore=FRAMES:SEED:IDLE:PREFIX:ENTRY:FLAGFILE:BASESTATE  play one scene again and again from the name screen: every new menu is saved and all its options are tried,
// and each fresh start gets random story flags (FLAGFILE lines: address size value value ...). Pages go to PREFIX.txt, one picture per 25 new pages and per new menu.
static uint32_t W32(unsigned a){return*(uint32_t*)&G8(a);}
static NSData*core_ddr;
// minigames replace the main program (BALL.EXE), so while exploring they are skipped: a random result goes to save byte 1 (80047e90 patched in memory)
static void nogame(void){if(W32(0x80047f9c)!=0x0c011f80&&W32(0x80047f9c)!=0)return;*(uint32_t*)&G8(0x80047f90)=0x24010000|(rand()%3);*(uint32_t*)&G8(0x80047f94)=0xa0410001;*(uint32_t*)&G8(0x80047f9c)=0;*(uint32_t*)&G8(0x80047fa0)=0;}
// FORCE=file.f: hold branches of the scene at one side ("address new old", hex; from coverage/force.py) and stop once every line of file.t has been shown
static unsigned fw[4000][3];static int nfw=0;static NSMutableSet*want=nil;
static void force(void){static int in=0;if(!in){in=1;char*e=getenv("FORCE");if(e){FILE*f=fopen(e,"r");while(f&&nfw<4000&&fscanf(f,"%x %x %x",fw[nfw],fw[nfw]+1,fw[nfw]+2)==3)nfw++;if(f)fclose(f);
  NSMutableString*n=[NSMutableString stringWithUTF8String:e];[n replaceCharactersInRange:NSMakeRange(n.length-1,1) withString:@"t"];want=[NSMutableSet new];char l[400];f=fopen([n UTF8String],"r");while(f&&fgets(l,400,f)){size_t k=strlen(l);while(k&&(l[k-1]=='\n'||l[k-1]==' '))k--;if(k)[want addObject:[NSData dataWithBytes:l length:k]];}if(f)fclose(f);}}
 for(int i=0;i<nfw;i++)if(*(uint32_t*)&G8(fw[i][0])==fw[i][2])*(uint32_t*)&G8(fw[i][0])=fw[i][1];}
static int got(const char*l){if(!want)return 0;size_t k=strlen(l);while(k&&l[k-1]==' ')k--;[want removeObject:[NSData dataWithBytes:l length:k]];if(k>2&&(uint8_t)l[0]==0x82)[want removeObject:[NSData dataWithBytes:l+2 length:k-2]];return !want.count;}
static void explore(int frames,int seed,int idle,NSString*pre,NSString*entry,NSString*ff,NSString*base){srand(seed);
 NSMutableArray*Q=[NSMutableArray new];NSMutableDictionary*K=[NSMutableDictionary new];NSMutableSet*P=[NSMutableSet new];NSArray*F=[[NSString stringWithContentsOfFile:ff encoding:NSUTF8StringEncoding error:nil]componentsSeparatedByString:@"\n"];
 NSData*S=[NSData dataWithContentsOfFile:base];FILE*f=fopen([[pre stringByAppendingString:@".txt"]UTF8String],"w");int t=0,starts=0,paths=0,np=0,nm=0,nstop=0;uint8_t own[64];core_ddr=[(NSData*)nil copy];
 ff_=fopen([[pre stringByAppendingString:@"_f.txt"]UTF8String],"w");fs_=[NSMutableSet new];
 while(t<frames){@autoreleasepool{char last[768]={0};int still=0,away=0,opt=-1;if(!Q.count&&starts&&[entry hasSuffix:@"End"])break;static int disc=1;NSError*e=nil;paths++;
  if(Q.count){NSUInteger i=rand()%Q.count;NSArray*q=Q[i];[Q removeObjectAtIndex:i];NSData*d=[q[0] decompressedDataUsingAlgorithm:NSDataCompressionAlgorithmLZ4 error:&e];if([q[2] intValue]!=disc){disc=[q[2] intValue];setdisc(disc);}[core deserializeState:d withError:&e];run(1);opt=[q[1] intValue];}
  else{if(disc!=1){disc=1;setdisc(1);}[core deserializeState:S withError:&e];run(1);strcpy((char*)&G8(0x8008f570),[entry UTF8String]);uint8_t b[64];memcpy(b,&G8(0x800d4000),64);tap(btn(@"circle"),6,1);int n=0;while(!memcmp(b,&G8(0x800d4000),64)&&n++<3000)run(1);
   fprintf(f,"[start %d:",starts);NSMutableArray*A=[NSMutableArray new];for(NSString*l in F){NSArray*w=[l componentsSeparatedByString:@" "];if(w.count<3||(!starts&&rand()%2)||rand()%4==0)continue;[A addObject:@[@(strtoul([w[0] UTF8String],0,16)),w[1],w[2+rand()%(w.count-2)]]];}
   for(NSArray*a in A)fprintf(f," %x=%s",[a[0] unsignedIntValue],[a[2] UTF8String]);fprintf(f,"]\n");
   for(int i=0;i<90&&!G8(0x80092640);i++){force();strcpy((char*)&G8(0x8001107c),"Tanaka");strcpy((char*)&G8(0x80011074),"Ken");for(NSArray*a in A){unsigned x=[a[0] unsignedIntValue];if([a[1] intValue]==4)*(uint32_t*)&G8(x)=[a[2] intValue];else if([a[1] intValue]==2)*(uint16_t*)&G8(x)=[a[2] intValue];else G8(x)=[a[2] intValue];}run(1);t++;}
   if(getenv("EVS")){NSArray*v=[[NSString stringWithUTF8String:getenv("EVS")]componentsSeparatedByString:@","];int x=[v[(starts+seed)%v.count] intValue];G8(0x80013000)=x;strcpy((char*)&G8(0x80013001),"Kenny");fprintf(f,"[evs %d]\n",x);}memcpy(own,&G8(0x800d4000),64);starts++;}
  nogame();force();int t0=t;
  while(t<frames&&t-t0<200000){@autoreleasepool{int nc=G16(0x8008f328);
   if(nc>1||opt>=0){if(opt<0){run(20);t+=20;nc=G16(0x8008f328);NSMutableString*k=[NSMutableString stringWithFormat:@"%d",nc];for(int i=0;i<nc&&i<20;i++)[k appendFormat:@"|%@",[[NSString alloc]initWithBytes:&G8(0x80091218+i*258) length:strnlen((char*)&G8(0x80091218+i*258),250) encoding:NSShiftJISStringEncoding]?:@"BAD"];
      NSMutableArray*m=K[k];if(!m){K[k]=m=[NSMutableArray new];for(int i=0;i<nc;i++)[m addObject:@0];nm++;fprintf(f,"[menu]\n");for(int i=0;i<nc&&i<20;i++)fprintf(f,"%s\n",(char*)&G8(0x80091218+i*258));if(nm<200)shot([NSString stringWithFormat:@"%@_c%03d.png",pre,nm]);}
      opt=rand()%nc;if([k containsString:@"Keep playing"])opt=1;
      else{NSData*d=nil;int first=-1;for(int i=0;i<nc;i++)if([m[i] intValue]==0){m[i]=@1;if(first<0)first=i;else{if(!d)d=[[core serializeStateWithError:&e]compressedDataUsingAlgorithm:NSDataCompressionAlgorithmLZ4 error:&e];if(d&&Q.count<400)[Q addObject:@[d,@(i),@(disc)]];}}if(first>=0)opt=first;}}
     for(int i=0;i<opt;i++){tap(btn(@"down"),4,10);t+=14;}opt=-1;}
   force();{static int ta=0;if(!ta)ta=getenv("TAP")?atoi(getenv("TAP")):16;tap(btn(@"circle"),4,ta);t+=4+ta;}char*r=(char*)&G8(0x80092640);
   if(want){int a=0;for(int i=0;i<3;i++)if(r[i*256])a|=got(r+i*256);if(nc>0)for(int i=0;i<nc&&i<20;i++)a|=got((char*)&G8(0x80091218+i*258));if(a){for(int i=0;i<3;i++)if(r[i*256])fprintf(f,"%s\n",r+i*256);fprintf(f,"[all wanted lines shown]\n");shot([pre stringByAppendingString:@"_got.png"]);t=frames;break;}}
   char*q=0;for(int i=0;i<3&&!q;i++)q=askdisc(r+i*256);
   if(q){int d=askn(q);if(d!=disc&&d>0&&d<3){fprintf(f,"[disc %d]\n",d);char o[768];memcpy(o,r,768);setdisc(d);disc=d;if(t-t0<600){int n=0;while(n++<3000&&(!memcmp(o,r,768)||!r[0])){if(n%60==0){tap(btn(@"circle"),4,1);t+=5;}run(1);t++;}memcpy(own,&G8(0x800d4000),64);}}}
   if(memcmp(own,&G8(0x800d4000),64)){int dance=[core_ddr isEqual:[NSData dataWithBytes:&G8(0x800d4000) length:64]];if(dance&&!away)fprintf(f,"[dance]\n");if(dance&&getenv("SKIPDANCE")&&rand()%atoi(getenv("SKIPDANCE")))break;if(dance){still=0;static int nds=0;if(away%300==0&&nds<120)shot([NSString stringWithFormat:@"%@_dance%03d.png",pre,++nds]);}if((away+=20)>(dance?15000:1500)){fprintf(f,"[left]\n");break;}}else away=0;
   // WAITON=text: when a page holds it, show memory at once and after 60 frames without a button, take a picture and stop
   if(getenv("WAITON")&&(strstr(r,getenv("WAITON"))||strstr(r+256,getenv("WAITON"))||strstr(r+512,getenv("WAITON")))){for(int k=0;k<4;k++){printf("+%d: %s / %s / %s\n",k*20,r,r+256,r+512);run(20);}run(100);shot([pre stringByAppendingString:@"_wait.png"]);fflush(stdout);_exit(0);}
   if(memcmp(last,r,768)){memcpy(last,r,768);still=0;NSData*h=[NSData dataWithBytes:r length:768];if(r[0]&&![P containsObject:h]){[P addObject:h];for(int i=0;i<3;i++)if(r[i*256])fprintf(f,"%s\n",r+i*256);static int ev=0;if(!ev)ev=getenv("EVERY")?atoi(getenv("EVERY")):25;if(++np%ev==(ev>1))shot([NSString stringWithFormat:@"%@_%04d.png",pre,np]);if(getenv("EVS")&&(strstr(r,"%e")||strstr(r+256,"%e")||strstr(r+512,"%e"))){if(getenv("ESTATE")){[[core serializeStateWithError:nil] writeToFile:[NSString stringWithUTF8String:getenv("ESTATE")] atomically:YES];printf("state saved\n");fflush(stdout);_exit(0);}run(150);t+=150;shot([NSString stringWithFormat:@"%@_e%04d.png",pre,np]);}}}
   else if((still+=20)>=600&&disc==1&&!r[0]&&t-t0<4000&&([entry hasSuffix:@"End"]||[entry isEqual:@"sKd0215"])){fprintf(f,"[disc 2]\n");disc=2;setdisc(2);int n=0;while(n++<4000&&!r[0]){if(n%60==0){tap(btn(@"circle"),4,1);t+=5;}run(1);t++;}memcpy(own,&G8(0x800d4000),64);still=0;}
   else if(still>=idle){nstop++;fprintf(f,"[stopped %d after: %s | overlay %08x flag %d]\n",nstop,r,W32(0x800d4000),nc);if(nstop<30)shot([NSString stringWithFormat:@"%@_stop%02d.png",pre,nstop]);break;}}}
  if(t-t0>=200000)fprintf(f,"[long]\n");fflush(f);
  if(!Q.count&&starts>400)break;}}
 fclose(ff_);ff_=nil;
 fprintf(f,"[done]\n");fclose(f);printf("%s frames %d starts %d paths %d pages %d menus %d stops %d left in queue %d\n",[pre UTF8String],t,starts,paths,np,nm,nstop,(int)Q.count);}
// route=FRAMES:SEED:PREFIX:DISC  play straight on from the loaded state: random choices, disc changed when the picture stands still at the disc prompt, minigames skipped.
// STILL=frames (default 600) is how long the picture must stand still before the disc is changed; too short and a pause in the story is taken for the prompt.
// Logs pages, each new scene name (8008f570) and a picture every 60 pages; stops after a very long wait or back at the title.
static uint32_t pic(void){const uint32_t*p=(const uint32_t*)buf;Sz z=[core bufferSize];uint32_t h=0;for(int i=0;i<z.w*z.h;i+=7)h=h*31+p[i];return h;}
static void route(int frames,int seed,NSString*pre,int disc,NSString*sv){srand(seed);FILE*f=fopen([[pre stringByAppendingString:@".txt"]UTF8String],"a");char last[768]={0},sc[16]={0};int still=0,same=0,np=0,ns=0;uint32_t h=0;
 for(int t=0;t<frames;){@autoreleasepool{int nc=G16(0x8008f328);nogame();
  if(strncmp(sc,(char*)&G8(0x8008f570),15)){strncpy(sc,(char*)&G8(0x8008f570),15);fprintf(f,"[scene %d at frame %d: %s | flags %d %d]\n",++ns,t,sc,(int)G8(0x800110b8),(int)W32(0x80011070));fflush(f);}
  if(nc>1){run(20);t+=20;nc=G16(0x8008f328);int o=nc>0?rand()%nc:0;fprintf(f,"[menu]\n");for(int i=0;i<nc&&i<20;i++){char*c=(char*)&G8(0x80091218+i*258);fprintf(f,"%s\n",c);if(strstr(c,"Keep playing"))o=i;}fprintf(f,"[pick %d]\n",o+1);for(int i=0;i<o;i++){tap(btn(@"down"),4,10);t+=14;}}
  tap(btn(@"circle"),4,16);t+=20;char*r=(char*)&G8(0x80092640);uint32_t g=pic();same=g==h?same+20:0;h=g;
  if(memcmp(last,r,768)){memcpy(last,r,768);still=0;same=0;if(r[0]){for(int i=0;i<3;i++)if(r[i*256])fprintf(f,"%s\n",r+i*256);if(++np%60==1)shot([NSString stringWithFormat:@"%@_%04d.png",pre,np]);}}
  else{still+=20;if(still%3000==0)shot([NSString stringWithFormat:@"%@_still%06d.png",pre,t]);
   static int sw=0;if(!sw)sw=getenv("STILL")?atoi(getenv("STILL")):600;if(same>=sw&&!r[0]){shot([NSString stringWithFormat:@"%@_disc_at%06d.png",pre,t]);disc=3-disc;fprintf(f,"[picture still, disc %d at frame %d]\n",disc,t);setdisc(disc);same=-3000;}
   if(still>40000){fprintf(f,"[stopped at frame %d]\n",t);break;}}
  fflush(f);}}
 fprintf(f,"[end]\n");fclose(f);printf("%s pages %d scenes %d\n",[pre UTF8String],np,ns);}
// until=FRAMES:SEED:TEXT  play on (random choices) until a menu with TEXT in it is open
static void until(int frames,int seed,NSString*txt){srand(seed);int disc=1;for(int t=0;t<frames;){@autoreleasepool{int nc=G16(0x8008f328);
  if(nc>1){run(20);t+=20;nc=G16(0x8008f328);for(int i=0;i<nc&&i<20;i++)if(strstr((char*)&G8(0x80091218+i*258),[txt UTF8String])){printf("menu found at frame %d\n",t);return;}int o=rand()%nc;while(o--){tap(btn(@"down"),4,10);t+=14;}}
  tap(btn(@"circle"),4,16);t+=20;char*r=(char*)&G8(0x80092640);char*q=0;for(int i=0;i<3&&!q;i++)q=strstr(r+i*256,"DISC ");if(q){int d=q[5]-'0';if(d!=disc&&d>0&&d<3){setdisc(d);disc=d;}}}}
 puts("menu not found");}
int main(int c,char**v){@autoreleasepool{
 NSString*P=[NSHomeDirectory() stringByAppendingPathComponent:@"Library/Application Support/OpenEmu"];bios=[P stringByAppendingPathComponent:@"BIOS"];
 sup=[NSString stringWithUTF8String:v[1]];[[NSFileManager defaultManager]createDirectoryAtPath:sup withIntermediateDirectories:YES attributes:nil error:nil];
 if(!dlopen("/Applications/OpenEmu.app/Contents/Frameworks/OpenEmuBase.framework/Versions/A/OpenEmuBase",RTLD_NOW|RTLD_GLOBAL)){puts(dlerror());return 1;}
 NSBundle*b=[NSBundle bundleWithPath:[P stringByAppendingPathComponent:@"Cores/Mednafen.oecoreplugin"]];NSError*e=nil;if(![b loadAndReturnError:&e]){NSLog(@"%@",e);return 1;}
 Class M=NSClassFromString(@"MednafenGameCore");Class K=objc_allocateClassPair(M,"QuietCore",0);
 class_addMethod(K,@selector(supportDirectoryPath),(IMP)sp,"@@:");class_addMethod(K,@selector(batterySavesDirectoryPath),(IMP)sp,"@@:");class_addMethod(K,@selector(biosDirectoryPath),(IMP)bp,"@@:");objc_registerClassPair(K);
 ram=(uint8_t*)(__bridge void*)M-0xe1bee8+0xe43cc0;
 core=[[K alloc]init];[core setSystemIdentifier:@"openemu.system.psx"];[core setSystemRegion:@"Japan"];
 if(![core loadFileAtPath:[NSString stringWithUTF8String:v[2]] error:&e]){NSLog(@"load failed %@",e);return 1;}
 [core setupEmulation];Sz z=[core bufferSize];buf=calloc(z.w*z.h,8);const void*g=[core getVideoBufferWithHint:buf];if(g&&g!=buf)buf=(uint8_t*)g;
 for(int i=3;i<c;i++)@autoreleasepool{NSArray*k=[[NSString stringWithUTF8String:v[i]]componentsSeparatedByString:@"="];NSString*o=k[0];NSString*a=k.count>1?k[1]:@"";NSArray*t=[a componentsSeparatedByString:@":"];
  int(^n)(int,int)=^(int j,int d){return(int)t.count>j?[t[j] intValue]:d;};
  if([o isEqual:@"run"])run([a intValue]);else if([o isEqual:@"tap"])tap(btn(t[0]),n(1,6),n(2,30));
  else if([o isEqual:@"mash"])for(int j=n(1,1);j>0;j--)tap(btn(t[0]),n(2,4),n(3,16));
  else if([o isEqual:@"poke"]){const char*q=[t[1] UTF8String];strcpy((char*)&G8(strtoul([t[0] UTF8String],0,16)),q);}
  else if([o isEqual:@"copyw"]){unsigned a=strtoul([t[0] UTF8String],0,16),b=strtoul([t[1] UTF8String],0,16);memmove(&G8(b),&G8(a),n(2,4));}
  else if([o isEqual:@"peek"])printf("%s\n",(char*)&G8(strtoul([t[0] UTF8String],0,16)));
  else if([o isEqual:@"auto"])autoplay([t[0] intValue],n(1,1),n(2,3000),t[3],n(4,0));
  else if([o isEqual:@"explore"])explore([t[0] intValue],n(1,1),n(2,9000),t[3],t[4],t[5],t[6]);
  else if([o isEqual:@"route"])route([t[0] intValue],n(1,1),t[2],n(3,1),t.count>4?t[4]:@"");
  else if([o isEqual:@"until"])until([t[0] intValue],n(1,1),t[2]);
  else if([o isEqual:@"look"]){unsigned q=strtoul([t[0] UTF8String],0,16);printf("%08x:",q);for(int j=0;j<n(1,16);j++)printf(" %02x",G8(q+j));puts("");}
  else if([o isEqual:@"hex"]){unsigned q=strtoul([t[0] UTF8String],0,16);const char*h=[t[1] UTF8String];for(;h[0]&&h[1];h+=2,q++){unsigned x;sscanf(h,"%2x",&x);G8(q)=x;}}
  else if([o isEqual:@"ram"])[[NSData dataWithBytes:ram length:0x200000]writeToFile:a atomically:YES];
  else if([o isEqual:@"shot"])shot(a);else if([o isEqual:@"disc"])setdisc([a intValue]);
  else if([o isEqual:@"save"]){NSData*d=[core serializeStateWithError:&e];if(!d)NSLog(@"%@",e);else[d writeToFile:a atomically:YES];}
  else if([o isEqual:@"load"]){if(![core deserializeState:[NSData dataWithContentsOfFile:a] withError:&e])NSLog(@"load %@",e);run(1);}
  else{NSLog(@"?? %@",o);return 2;}}
 fflush(stdout);_exit(0);}}
