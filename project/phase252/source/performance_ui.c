/* Performance Edition: the original Beat Loop and Hot Cue controls remain
 * native. Only the lower Jump row and its selector are owned here. No audio
 * math, file I/O, thread, timer, polling wait or waveform reinitialization.
 * Native addresses are bound to the exact ARM1.82/factory1.15 application.
 * Layout coordinates require physical display/touch acceptance. */
#include <stdint.h>
#include "performance_ui.h"
#include "performance_settings.h"
#include "performance_native_assets.h"
#include "performance_jump_glyphs.h"
#include "performance_selector_bitmap.h"
typedef uint32_t U;
typedef uint16_t H;
typedef uint32_t PixelPair __attribute__((__may_alias__));
#define W(a) (*(volatile U *)(uintptr_t)(a))
#define B(a) (*(volatile uint8_t *)(uintptr_t)(a))
#define F(a,t) ((t)(a))
#define PHYS(a) ((a)&0x1fffffffu)
#define MAGIC 0x50313953u
#define KEY 0x50450000u
#define QSIZE 8u
enum { SX=12,SY=232,SW=72,SH=64,JX=116,JY=232,JW=504,JH=68 };
enum { CMD_HOT=1,CMD_JUMP=2,CMD_FIRST=3,CMD_LAST=8 };
typedef struct {U command,root,epoch,generation;} Command;
static struct {
 U handles[2],root,epoch,painted_mode,painted_press,ready,failed;
 volatile U published,mode,press,write,read;
 Command commands[QSIZE];
} ui __attribute__((section(".data.pe_ui")))={
 .painted_mode=0xffffffffu,.painted_press=0xffffffffu
};
/* Producer-private gesture state; GUI never clears it while a finger is down.
 * A captured sequence continues feeding a neutral release to the original
 * sampler, even if a modal or screen transition interrupts the gesture. */
static struct {U down,captured,key,x,y,root,epoch,generation,cancel;}
 touch __attribute__((section(".data.pe_touch")))={0};
static int pointer(U p){return !(p&3u)&&PHYS(p)>=0x08000000u&&PHYS(p)<=0x0fffffa0u;}
static U mode(void){return W(0x080f7f0cu)==MAGIC?((W(0x080f7f10u)>>4)&1u):0;}
static U context(void){
 U i=W(0x0ba39a64u),table=W(0x0e7369fcu),root=W(0x0e735fbcu);
 if(i>=24u||PHYS(table)!=0x0e7367a8u||(table&3u)||W(table+i*24u)||
    W(0x0e7337b0u)||(B(0x0ba39a60u)&8u)||!pointer(root))return 0;
 U window=F(0x08d1e556u,U(*)(U))(F(0x08d23c16u,U(*)(void))());
 if(!pointer(window))return 0;
 for(U n=0,p=root;n<32u;n++){
  if(!pointer(p))return 0;
  if(PHYS(p)==PHYS(window))return root;
  if(!W(p+12u))return 0;
  p=W(p+8u);
 }
 return 0;
}
static int front(U h){return h>=0x09d35764u&&h<0x09d39764u&&!((h-0x09d35764u)&63u);}
static int owned(U h,U which){
 if(which>1u||!front(h))return 0;
 U geometry=which?(JW|(JH<<16)):(SW|(SH<<16)),back=W(h+28u);
 return W(h)==geometry&&W(h+4u)==KEY+which&&W(h+12u)==0&&
  (W(h+24u)&0x40000000u)&&pointer(back)&&(W(back)&0x40000000u)&&
  W(back+8u)==geometry&&W(back+28u)==0x0a4c78e4u;
}
static int visible(U which,U on){
 U h=ui.handles[which];
 return owned(h,which)&&F(0x08c2acc0u,U(*)(U,U,U))(h,on?1u:2u,8u)==0;
}
static int create(U which){
 if(ui.handles[which])return owned(ui.handles[which],which);
 U d[13]={0};
 d[2]=which?(JW|(JH<<16)):(SW|(SH<<16));d[3]=9;d[5]=KEY+which;
 d[7]=which?JX:SX;d[8]=which?JY:SY;
 U result=F(0x08c2d510u,U(*)(U*,U*))(&ui.handles[which],d);
 U h=ui.handles[which];
 if(result||!owned(h,which))return 0;
 /* Reorder the backend while retaining a unique frontend registry identity.
  * Priority zero is the frontmost native GUI layer. Equal priority is inserted
  * after existing objects. No semaphore is held during map, paint or seek. */
 U sem=W(0x0e70fe30u);
 if(!sem)return 0;
 F(0x08c35ae8u,void(*)(U))(sem);
 U back=W(h+28u);F(0x08c35d88u,void(*)(U,U))(back,0);
 int ordered=owned(h,which)&&W(back+12u)==0;
 F(0x08c35b04u,void(*)(U))(sem);
 if(!ordered||F(0x08c2acc0u,U(*)(U,U,U))(h,1,1))return 0;
 return visible(which,0);
}
/* Static native assets already present in the protected firmware. Use the
 * same RGB565 pixels and antialiased digits as the native controls. No font
 * engine, per-frame I/O, bitmap copies in ROM, or calibration SDK calls. */
static void fill(H*p,U pitch,U width,U height,U x,U y,U w,U h,H color){
 if(x>=width||y>=height||w>width-x||h>height-y)return;
 U pair=(U)color|((U)color<<16);
 for(U j=0;j<h;j++){
  H*d=p+(y+j)*pitch+x;U left=w;
  if(((uintptr_t)d&3u)&&left){*d++=color;left--;}
  PixelPair*q=(PixelPair*)d;
  while(left>=8u){q[0]=q[1]=q[2]=q[3]=pair;q+=4;left-=8u;}
  while(left>=2u){*q++=pair;left-=2u;}
  if(left)*(H*)q=color;
 }
}
/* Explicit blue treatment of the owned controls only. Preserve native bevel,
 * texture, black seam and key; perform this bounded work only on dirty paint. */
static H blue_face(H v){return v?v:0x0841u;}
static void face_span(H*d,const H*s,U n){
 for(U i=0;i<n;i++){H v=s[i];if(v!=PE_NATIVE_TRANSPARENT)d[i]=blue_face(v);}
}
static void face(H*p,U pitch,U width,U height,U x,U down,U join_right){
 if(x>=width||80u>width-x||height<65u)return;
 const PeNativeAsset*a=down?&pe_asset_face_pressed:&pe_asset_face_normal;
 const H*s=(const H*)(uintptr_t)a->address;
 /* The verified native interior repeats columns8..11. Rebuild it by pairs,
  * including the old CALL rectangle, instead of inspecting every interior
  * pixel. Bounds/transparency stay with the native border path. No cache. */
 for(U y=0;y<63u;y++,s+=80u){
  H*d=p+(y+2u)*pitch+x;
  if(y>=3u&&y<60u){
   face_span(d,s,8u);
   /* Build audit proves these four immutable pixels are nonzero/non-key. */
   H a=s[8],b=s[9],c=s[10],e=s[11];
   if(!((uintptr_t)d&3u)){
    PixelPair *q=(PixelPair*)(d+8u);U ab=(U)a|((U)b<<16),ce=(U)c|((U)e<<16);
    for(U n=0;n<15u;n++){q[0]=ab;q[1]=ce;q+=2;}
    q[0]=ab;
   }else{
    H*q=d+8u;
    for(U n=0;n<15u;n++){q[0]=a;q[1]=b;q[2]=c;q[3]=e;q+=4;}
    q[0]=a;q[1]=b;
   }
   face_span(d+70u,s+70u,8u);
  }else face_span(d,s,78u);
  if(join_right){
   U sx=y==0u||y==62u?74u:10u;
   d[78]=blue_face(s[sx]);d[79]=blue_face(s[sx+1u]);
  }else face_span(d+78u,s+78u,2u);
  }
}
static void selector(H*p,U pitch,U width,U height,U mode,U press){
 (void)width;(void)height;
 U shown=press==CMD_HOT?0u:press==CMD_JUMP?1u:mode;
 /* Keep every original MK2 font/bevel pixel. Centre each original cell in
  * an equal 32-pixel touch cell; do not scale, retype or filter the labels.
  * The two-cell group shares the native lower pad row's vertical centre. */
 for(U y=0;y<55u;y++)for(U x=0;x<68u;x++){
  U target_y=y<27u?y+2u:y-27u+34u;
  p[target_y*pitch+x+2u]=pe_selector_palette[pe_selector_image[shown][y*68u+x]];
 }
}
static void number(H*p,U pitch,U x,const uint8_t*mask){
 for(U y=0;y<16u;y++)for(U col=0;col<12u;col++){
  U a=mask[y*12u+col];if(!a)continue;
  H*pixel=&p[(28u+y)*pitch+x+34u+col];U v=*pixel;
  U r=(((v>>11)&31u)*(32u-a)+31u*a+16u)>>5;
  U g=(((v>>5)&63u)*(32u-a)+63u*a+16u)>>5;
  U b=((v&31u)*(32u-a)+31u*a+16u)>>5;
  *pixel=(H)((r<<11)|(g<<5)|b);
 }
}
static void direction(H*p,U pitch,U w,U h,U x,U right){
 /* One continuous white line across the pair, with mirrored trapezoid
  * tabs next to its centre seam. These are static control pixels only. */
 fill(p,pitch,w,h,x+(right?0u:4u),5u,right?77u:76u,2u,0xae5bu);
 for(U y=0;y<10u;y++){
  U start=right?0u:50u+y/2u,count=30u-y/2u;
  fill(p,pitch,w,h,x+start,7u+y,count,1u,0xae5bu);
 }
 for(U copy=0;copy<2u;copy++)for(U row=0;row<5u;row++){
  U distance=row>2u?row-2u:2u-row,count=3u-distance;
  U anchor=right?10u+copy*6u:63u+copy*6u;
  fill(p,pitch,w,h,x+(right?anchor:anchor-count),9u+row,count,1u,0x29eau);
 }
}
static int paint(U which,U current_mode,U press){
 U h=ui.handles[which],width=which?JW:SW,height=which?JH:SH;
 if(!owned(h,which))return 0;
 H*p=0;U bytes=0;
 if(F(0x08c2c8e4u,U(*)(U,H**,U*))(h,&p,&bytes))return 0;
 int valid=p&&!((uintptr_t)p&1u)&&!(bytes&1u)&&bytes>=width*2u&&bytes<=65536u;
 if(valid)valid=(uintptr_t)p<=UINT32_MAX-((height-1u)*bytes+width*2u);
 if(valid){
  U pitch=bytes>>1,complete=ui.painted_mode!=current_mode;
  /* Never leave zero/key holes over the still-native Hot Cue widgets. The
   * rectangle covers their complete Y232..294 extent, including outer edges
   * and all inter-pair spaces. 0841 is an opaque near-black RGB565 background. */
  if(!which||complete)fill(p,pitch,width,height,0,0,width,height,0x0841u);
  if(!which)selector(p,pitch,width,height,current_mode,press);
  else {
   static const uint8_t*const digits[3]={pe_jump_digit_1,pe_jump_digit_2,pe_jump_digit_4};
   for(U n=0;n<6;n++){
    if(!complete&&press!=CMD_FIRST+n&&ui.painted_press!=CMD_FIRST+n)continue;
    U x=(n>>1)*172u+(n&1u)*80u;
    face(p,pitch,width,height,x,press==CMD_FIRST+n,!(n&1u));
    direction(p,pitch,width,height,x,n&1u);
    number(p,pitch,x,digits[n>>1]);
   }
  }
 }
 return F(0x08c2c984u,U(*)(U))(h)==0&&valid;
}
static int release(void){
 int clear=1;
 for(U i=0;i<2u;i++){
  U h=ui.handles[i];
  if(!h)continue;
  /* A recycled/foreign handle is never hidden or destroyed. */
  if(!owned(h,i)){ui.handles[i]=0;continue;}
  (void)visible(i,0);
  if(F(0x08c2da2cu,U(*)(U))(h)==0)ui.handles[i]=0;else clear=0;
 }
 return clear;
}
void pe_ui_close(void){
 ui.published=0;ui.epoch++;ui.read=ui.write;ui.press=0;ui.ready=0;
 ui.painted_mode=ui.painted_press=0xffffffffu;
 if(release()){ui.root=0;ui.failed=0;}
}
static void set_mode(U m){
 if(mode()==m)return;
 /* Same native callback and existing journal, one commit per actual change. */
 bn_pref_performance_mode(m);
}
void pe_ui_tick(void){
 U root=context();
 if(!root){if(ui.root||ui.handles[0]||ui.handles[1])pe_ui_close();return;}
 if(ui.root!=root){pe_ui_close();if(ui.handles[0]||ui.handles[1])return;ui.root=root;}
 if(ui.failed)return;
 if(!ui.ready){
  if(!create(0)){ui.failed=1;ui.published=0;(void)release();return;}
  ui.ready=1;
 }
 U generation=W(0x080f7f14u),limit=ui.write;
 /* One bounded batch. A stale press never seeks in a new screen/mode. */
 for(U count=0;ui.read!=limit&&count<QSIZE;count++){
  Command c=ui.commands[ui.read&(QSIZE-1u)];ui.read++;
  if(c.root!=root||c.epoch!=ui.epoch||c.generation!=generation)continue;
  if(c.command==CMD_HOT||c.command==CMD_JUMP){
   set_mode(c.command-CMD_HOT);generation=W(0x080f7f14u);
  }else if(c.command>=CMD_FIRST&&c.command<=CMD_LAST&&mode()){
   /* Native table enums1..6: (-1,+1,-2,+2,-4,+4). All native
    * source/play/Quantize/loop restrictions remain inside this engine. */
   F(0x08d4318eu,U(*)(U))(c.command-CMD_FIRST+1u);
  }
 }
 U m=mode(),press=ui.press;
 /* The larger bitmap is allocated lazily on the first Jump selection and
  * reused until this Performance view closes. Hot Cue alone needs only the
  * small selector; switching never allocates on every press. */
 if(m&&!create(1)){ui.failed=1;ui.published=0;(void)release();return;}
 if(ui.painted_mode!=m||ui.painted_press!=press){
  U changed=ui.painted_mode!=m;
  /* Compare the image actually shown, not the gesture identifier. A release
   * after a completed selection shows the same pixels. Mode changes still
   * repaint both surfaces and always commit the Jump row before showing it. */
  U selector=press==CMD_HOT?0u:press==CMD_JUMP?1u:m;
  U old_selector=ui.painted_press==CMD_HOT?0u:
   ui.painted_press==CMD_JUMP?1u:ui.painted_mode;
  U jump_press=press>=CMD_FIRST&&press<=CMD_LAST?press:0;
  U old_jump=ui.painted_press>=CMD_FIRST&&ui.painted_press<=CMD_LAST?ui.painted_press:0;
  if(((changed||selector!=old_selector)&&!paint(0,m,press))||
     (m&&(changed||jump_press!=old_jump)&&!paint(1,m,press))||
     (changed&&(!visible(0,1)||(ui.handles[1]&&!visible(1,m))))){
   ui.failed=1;ui.published=0;(void)release();return;
  }
  ui.painted_mode=m;ui.painted_press=press;
 }
 ui.mode=m;__asm__ volatile("":::"memory");ui.published=1;
}
static U hit(U x,U y,U m){
 if(x>=SX&&x<SX+SW&&y>=SY&&y<SY+SH)return y<SY+SH/2u?CMD_HOT:CMD_JUMP;
 if(m&&x>=JX&&x<JX+JW&&y>=JY&&y<JY+JH){
  U dx=x-JX;
  for(U i=0;i<6u;i++){
   U bx=(i>>1)*172u+(i&1u)*80u;
   if(dx>=bx&&dx<bx+80u)return CMD_FIRST+i;
  }
  return 9; /* Opaque inter-button gap: suppress underlying Hot Cue. */
 }
 return 0;
}
static void enqueue(U key){
 U w=ui.write;
 if(w-ui.read>=QSIZE)return; /* Saturation drops, never overwrites/replays. */
 ui.commands[w&(QSIZE-1u)]=(Command){key,touch.root,touch.epoch,touch.generation};
 __asm__ volatile("":::"memory");ui.write=w+1u;
}
unsigned pe_touch_filter(unsigned active,unsigned x,unsigned y,unsigned raw){
 (void)raw;
 if(!active){
  U captured=touch.captured;
  touch.down=touch.captured=touch.cancel=0;ui.press=0;return captured;
 }
 if(touch.down){
  if(!touch.captured)return 0;
  if(!ui.published||touch.root!=ui.root||touch.epoch!=ui.epoch||
     x+12u<touch.x||x>touch.x+12u||y+12u<touch.y||y>touch.y+12u)touch.cancel=1;
  return 1;
 }
 touch.down=1;
 U index=W(0x0ba39a64u),table=W(0x0e7369fcu);
 if(!ui.published||!ui.ready||index>=24u||PHYS(table)!=0x0e7367a8u||
    (table&3u)||W(table+index*24u)||W(0x0e7337b0u)||(B(0x0ba39a60u)&8u)||
    W(0x0e735fbcu)!=ui.root)return 0;
 U key=hit(x,y,ui.mode);if(!key)return 0;
 touch.captured=1;touch.key=key;touch.x=x;touch.y=y;touch.root=ui.root;
 touch.epoch=ui.epoch;touch.generation=W(0x080f7f14u);touch.cancel=0;
 ui.press=key;
 /* Match the native pad response: one request on contact, never on release.
  * The GUI still validates screen/epoch/generation before acting; no graphics
  * or seek executes in the sampler, and a held finger cannot retrigger. */
 if(key>=CMD_HOT&&key<=CMD_LAST)enqueue(key);
 return 1;
}
