/* Native 24px glyphs. No third-party artwork. Long artist labels use
   native marquee, only stationary fields go through this keyed image. */
#include <stdint.h>
typedef uint32_t U;
typedef uint16_t Ch;
typedef uint8_t Byte;
#define W(x) (*(volatile U*)(uintptr_t)(x))
#define B(x) (*(volatile Byte*)(uintptr_t)(x))
#define H(x) (*(volatile Ch*)(uintptr_t)(x))
enum { STRIDE=336, HIGH=24, SLOTS=14, FRONT=0xba39ab4+0x110c+544 };
U records[SLOTS][11];
static Ch pixels[SLOTS][STRIDE*HIGH] __attribute__((aligned(32)));
typedef struct {U icon,selected,green;Ch text[13];} Stamp;
static Stamp stamp[SLOTS];
static U live[7];
static U sharp(Ch c){return c=='#';}
static U note(const Ch *p){
 Ch t[9];U n=0;
 for(;n<8 && p[n]!=' ';n++)t[n]=p[n];
 t[n]=0;
 if(n<1)return 12;
 if(t[0]>='1' && t[0]<='9'){
  U v=t[0]-'0',i=1;
  if(n>2 && t[1]>='0' && t[1]<='9'){v=v*10+t[1]-'0';i++;}
  if(n!=i+1 || v>12 || (t[i]!='A'&&t[i]!='B'))return 12;
  /* Camelot 8B=C, 8A=Am. */
  return (7*v+4+(t[i]=='A'?9:0))%12;
 }
 U c=t[0]|32;
 if(c<'a'||c>'g')return 12;
 static const Byte letter[7]={9,11,0,2,4,5,7};
 U v=letter[c-'a'],i=1;
 if(sharp(t[i])){v++;i++;}
 else if(t[i]=='b'){v+=11;i++;}
 if(i==n || (i+1==n && (t[i]|32)=='m'))return v%12;
 if(i+3==n && (t[i]|32)=='m' && (((t[i+1]|32)=='i' && (t[i+2]|32)=='n') || ((t[i+1]|32)=='a' && (t[i+2]|32)=='j')))return v%12;
 return 12;
}
static U width(const Ch *s,U n){
 U w=0;
 for(U i=0;i<n && s[i]!=' ';i++){
   if(s[i]<33 || s[i]>126)return 999;
   w+=B(0x8e3c8f4+s[i]);
 }
 return w;
}
static void glyphs(Ch *base,U x,const Ch *s,U n,Ch ink){
 for(U i=0;i<n && s[i]!=' ';i++){
  U ch=s[i],w=B(0x8e3c8f4+ch);
  if(w>24 || x+w>STRIDE)return;
  const Byte *f=(const Byte*)(W(0x8e60698)+ch*72);
  for(U y=0;y<24;y++,f+=3){
    U bits=(f[0]<<16)|(f[1]<<8)|f[2];
    Ch *dst=base+y*STRIDE+x;
    for(U j=0;j<w;j++,bits<<=1)if(bits&0x800000)dst[j]=ink;
  }
  x+=w;
 }
}
U paint_row(U row,U icon){
 if(row>=7)return icon;
 U front=FRONT+544*row;
 const Ch *p=(const Ch*)(front+42);
 if(p[0]!=0xe705 || p[1]!=0xe706 || p[15]!=0xe707 || !p[16])return icon;
 U selected=(W(0xe7369e8+12)==row);
 U green=W(front+16)==2;
 if(icon!=5 && icon!=6 && icon!=7 && icon!=56 && icon!=57)icon=5+selected;
 const Ch *b=p+2,*k=p+7;
 U bw=width(b,5),kw=width(k,8);
 if(bw>78 || kw>56 || !kw || !bw)return icon;
 U ix=row+live[row];
 Stamp *s=&stamp[ix];
 if(records[ix][1] && s->icon==icon && s->green==green && s->selected==selected){
  U i=0;while(i<13 && s->text[i]==b[i])i++;
  if(i==13)return 0x1200+ix;
 }
 ix=row+7-live[row];s=&stamp[ix];
 s->icon=icon;s->selected=selected;s->green=green;
 for(U i=0;i<13;i++)s->text[i]=b[i];
 Ch *buf=pixels[ix];
 const Ch *logo=(const Ch*)(0x8100000+W(0x8100000+44*icon+32));
 U cold=!records[ix][1];
 if(cold){
   U *r=records[ix];
   r[1]=STRIDE+(HIGH<<16);r[6]=2;r[8]=(U)buf-0x8100000;
   for(U y=0;y<HIGH;y++)for(U x=24;x<192;x++)buf[y*STRIDE+x]=0xf81f;
 }
 for(U y=0;y<HIGH;y++){
   Ch *v=buf+y*STRIDE;
   for(U x=0;x<24;x++)v[x]=*logo++;
   for(U x=192;x<STRIDE;x++)v[x]=0xf81f;
 }
 static const Ch palette[2][13]={
   {0xff28,0xfd8a,0xffc7,0xb7e6,0x572a,0x1fd8,0x367f,0x5d1f,0xa45f,0xf43a,0xfb51,0xfaae,0xffff},
   {0x9a00,0x99a0,0x7b00,0x5340,0x02c4,0x036b,0x0310,0x19b5,0x5812,0x8010,0x980b,0x9804,0}
 };
 U pitch=note(k);
 Ch color=green && pitch<12?(selected?0x0324:0x07e0):palette[selected][pitch];
 glyphs(buf,265-bw,b,5,selected?0:0xffff);
 glyphs(buf,331-kw,k,8,color);
 /* Publish only after all pixels in the inactive bank have been written.
    The gap is transparent and remains immutable. */
 for(U y=0;y<HIGH;y++){
   U ptr=(U)(buf+y*STRIDE);
   for(U off=0;off<STRIDE*2;off+=32){
     if(off==64 && !cold)off=384;
     __asm__ volatile("ocbp @%0"::"r"(ptr+off):"memory");
   }
 }
 live[row]=ix-row;
 return 0x1200+ix;
}
