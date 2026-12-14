#define main baseline_main
#include "page_base.c"
#undef main
#define BANK 0x0e735ca4u
static U frames,paints;
static U started,active,painted,touched,measures,changes,old;
static U label(U w,U p){W(w+48)=p;return 1;}
static U addr(U w,U i){return widget(w,i);}
static U font(U a,U b){(void)a;(void)b;return 0xa535000;}
static U timer(U screen,U event,U delay){
 T(screen,475);if(event==5){T(delay,30);return 1;}if(event==6){T(delay,200);return 1;}T(event,W(BANK));T(delay,500);
 started++;return 1;
}
static U measure(U a,U b,U result,U d,U text,U n){
 (void)a;(void)b;(void)d;
 T(text,active);n&=65535;T(n<=47,1);measures++;
 U width=0;
 for(U i=0;i<n&&i<47;i++){
  U c=H(text+2*i);
  if(!c)break;
  width+=c<256?B(0x8e3c8f4+c):24;
 }
 W(result)=width;W(result+4)=24;
 return 1;
}
static U clip(U a,U b,U limit,U result,U text,U n){
 (void)a;(void)b;T(text,active);n&=65535;T(n,47);T(limit,160);
 U i=0,x=0;
 while(i<n&&x<limit){x+=B(0x8e3c8f4+H(text+2*i));i++;}
 W(result)=i-1;W(result+4)=x;
 return 0;
}
static U gfx(U target,U font1,U type,U format,U text,U len,U a,U b,U c,U x){
 (void)font1;(void)format;(void)a;(void)b;(void)c;(void)x;
 T(target,0xa538000);T(type,17);T(text,active);T(len&65535,47);paints++;
 return 0;
}
static U surface(U p,U d){T(p,BANK+28);T(H(d+8),160);W(p)=0xa538000;return 0;}
static void setup(void){
 U saved[4],orig[4];
 for(U j=0;j<4;j++)orig[j]=W(0x8db7b58+4*j);
 for(U j=0;j<4;j++)saved[j]=W(0x8db7c48+4*j);
 init();
 patch(0x8c2c31e,(U)clip);
 for(U j=0;j<4;j++)W(0x8db7c48+4*j)=saved[j];
 for(U j=0;j<4;j++)W(0x8db7b58+4*j)=orig[j];
 patch(0x8c2ad4e,(U)yes);patch(0x8c2acc0,(U)yes);patch(0x8c2d31a,(U)yes);patch(0x8c2d19c,(U)gfx);
 patch(0x8c2c8e4,(U)yes);patch(0x8c2d510,(U)surface);
 W(0x8dc00b0)=0x80d5028;W(0x8dc03e8)=0x80d5028;
 W(ROOT)=VT;W(VT+80)=(U)addr;W(VT+60)=(U)label;W(VT+72)=(U)yes;
 patch(0x08db5ad6u,(U)yes);patch(0x08db5e40u,(U)no);
 patch(0x8d28488,(U)no);patch(0x8d207b4,(U)font);patch(0x8d207cc,(U)font);
 patch(0x8c2c00e,(U)yes);patch(0x8c2c1c8,(U)measure);patch(0x8db5a8c,(U)timer);
 /* Exit to the native epilogue after the seventh text, icon and position,
    before the separate cover / status / footer pass. */
 H(0x8dbdfe2)=0xd601;H(0x8dbdfe4)=0xa000|((0x8dbe30e - 0x8dbdfe4-4)/2);
 H(0x8dbdfe6)=9;W(0x8dbdfe8)=(U)yes;
 F(0x8dc047c,void(*)(void))();T(W(BANK),4);T(W(BANK+8),5);
 old=H(0x91c472c)==53;
}
static void one(U sel,U n,U flag,U page,U kind){
 W(UI)=W(UI+8)=7;W(UI+4)=sel;W(UI+12)=(sel+1)%7;
 W(ST+4)=4;B(ST)=1;W(ST+24)=0;W(LINE)=~0u;
 U before=started;active=front(sel,1)+74;W(BANK+24)=0;
 for(U row=0;row<7;row++){
  U t=front(row,1),p=t+42;
  B(t+12)=row==sel?flag:0;H(t+20)=7;W(t+16)=0;
  U title=front(row,0);
  B(title+12)=0;H(title+42)='X';H(title+44)=0;
  if(kind){
   H(p)=0xe705;H(p+2)=0xe706;H(p+30)=0xe707;
   for(U j=0;j<13;j++)H(p+4+2*j)=page?"143.0F#m     "[j]:"128.0C       "[j];
   p+=32;
  }
  for(U j=0;j<n;j++)H(p+2*j)=j?('a'+(row%7)):'W';
  H(p+2*n)=0;
 }
 /* This is the native secondary column entry used by DC0C0A. */
 F(W(0x8dc0c70),void(*)(void))();
 for(U row=0;row<7;row++){
  U iw=widget(ROOT,H(0xe7357ceu+2*(row+7))),tw=widget(ROOT,H(0xe7357eau+2*(row+7)));
  U id=W(iw+68),text=front(row,1)+42;
  T(W(tw+48),text+(kind?32:0));T(H(tw+28),kind?521:674);
  T(H(iw+24),344);T(B(text-30),row==sel?flag:0);
  if(id>=0x1200&&id<0x120e){
    painted++;
    T(id==0x1200+row||id==0x1207+row,1);
    U rec=F(0x8b29708,U(*)(U))(id);
    T(H(rec+4),336);T(H(rec+6),24);
    U buf=W(rec+12);T(buf>=0x92a1000&&buf+16128<=0x92e0000,1);
    U num=0,key=0;
    for(U y=0;y<24;y++)for(U x=192;x<=330;x++){
     U c=H(buf+2*(336*y+x));if(c==0xf81f)continue;
     if(x<265){num++;T(c,row==sel?0:65535);}
     else{key++;T(c!=0&&c!=65535,1);}
    }
    T(num>45,1);T(key>5,1);
    if(row==sel)touched++;
  }else T(id,50);
  T(id>=0x1200&&id<0x120e,kind&&!old);
 }
 U run=kind&&n==47&&!(flag&128)&&(!old||(flag&64));
 T(started-before,run);
 if(run){T(W(BANK+24),active);T(W(BANK+36),148);T(W(BANK+52),W(BANK));}
 if(kind&&n==47&&!flag){
  changes+=started-before;
  if(started>before){
   F(0x8dc0cce,void(*)(U,U,U))(0,0,4);
   T(W(BANK+80),0);T(W(BANK+96),active);T(W(BANK+52),5);T(W(BANK+28),0xa538000);
   for(U j=1;j<=16;j++){
    F(0x8dc0cce,void(*)(U,U,U))(0,0,5);
    T(W(BANK+80),0u-3*j);T(W(BANK+96),active);T(W(BANK+36),148);frames++;
   }
  }
 }
 cases++;
}
#ifdef WHEEL_TEST
int page_tests(void){
#else
int main(void){
#endif
 setup();
 for(U r=0;r<7;r++){
  one(r,47,0,0,1);one(r,47,0,1,1);
  one(r,2,0,0,1);one(r,47,128,0,1);one(r,47,64,1,1);one(r,12,0,0,0);
 }
 say("PAGE cases=");hex(cases);say(" checks=");hex(checks);say(" failures=");hex(bad);
 say(" painted=");hex(painted);say(" cursors=");hex(touched);say(" measured=");hex(measures);
 say(" timers=");hex(started);say(" automatic=");hex(changes);say(" frames=");hex(frames);say(" draws=");hex(paints);say("\n");
 return bad!=0;
}


