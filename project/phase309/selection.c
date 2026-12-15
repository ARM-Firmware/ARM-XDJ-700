#define WHEEL_TEST
#include "real_page.c"
#undef main
#define PREV 0x0ba6ae6cu
#define TITLE (BANK-116)
static U freed,restored,ghosts,stray,late,baseline,steps,stops,live,waits,liveGhost,waitGhost,reused;
static U release_surface(U p){T(p,0xa538000);freed++;return 0;}
static U set_text(U w,U value){
 if(w==widget(ROOT,18))return 0;
 T(w,W(BANK+20));W(w+44)=value;if(value)restored++;
 return 0;
}
static U cancel(U screen,U event){T(screen,475);T(event>=2&&event<=6,1);if(event==4||event==5)stops++;return 1;}
static void event(U e){F(0x8dc0cce,void(*)(U,U,U))(0,0,e);}
static void hook(void){
 U saved[4];
 for(U j=0;j<4;j++)saved[j]=W(0x8db5e40+4*j);
 setup();
 for(U j=0;j<4;j++)W(0x8db5e40+4*j)=saved[j];
 patch(0x8db5ad6,(U)cancel);patch(0x8c2da2c,(U)release_surface);patch(0x8d21514,(U)set_text);
 /* Execute the unmodified selection comparison, native cleanup, secondary
    page call, real animation dispatch and actual surface disposal.
    Skip unrelated header, title layout, status, cover & footer rendering. */
 H(0x8dc04c2)=0xde00|((0x8dc06e0-0x8dc04c4)/4);
 H(0x8dc04c4)=0xa000|((0x8dc08f6-0x8dc04c8)/2);H(0x8dc04c6)=9;
 H(0x8dc0972)=0xa000|((0x8dc0c08-0x8dc0976)/2);H(0x8dc0974)=9;
 H(0x8dc0c0e)=0xa000|((0x8dc0cb4-0x8dc0c12)/2);H(0x8dc0c10)=9;
 baseline=H(0x91c472c)==54;
}
static void select_row(U from,U to,U longrow,U second){
 W(ST+4)=4;B(ST)=1;W(ST+24)=0;W(PREV+24)=4;
 W(PREV+16)=W(PREV+20)=from;W(UI)=W(UI+8)=7;W(UI+4)=W(UI+12)=to;
 B(FRONT+4364)=4; /* a populated/replaced secondary page */
 for(U i=0;i<7;i++){
  U t=front(i,1),p=t+42;
  B(t+12)=0;H(t+20)=7;W(t+16)=0;
  H(p)=0xe705;H(p+2)=0xe706;H(p+30)=0xe707;
  for(U j=0;j<13;j++)H(p+4+2*j)=i==1?"137.0Gm      "[j]:"142.0Fm      "[j];
  U n=(i==longrow||i==second)?47:7;
  for(U j=0;j<n;j++)H(p+32+2*j)=n==7?(U)"Benabou"[j]:'a'+i;
  H(p+32+2*n)=0;
 }
 if(to==longrow||to==second)active=front(to,1)+74;
 F(TOP,void(*)(U,U,U))(0,0,0);
 for(U i=0;i<7;i++){
  U w=widget(ROOT,H(0xe7357eau+2*(i+7)));
  T(W(w+48),front(i,1)+74);
 }
}
static void trial(U from,U to,U advance,U next){
 U initial=started,begin=paints;
 select_row(from,from,from,9);T(started,initial+1);T(W(BANK+52),4);
 if(advance){
  event(4);T(W(BANK+52),5);T(W(BANK+28),0xa538000);
  for(U k=0;k<advance;k++)event(5);
  T(W(BANK+80),0u-3*advance);T(paints,begin+1+2*advance);live++;
  B(FRONT+4364)=0;
  F(TOP,void(*)(U,U,U))(0,0,0);
  T(W(BANK+52),5);T(W(BANK+80),0u-3*advance);T(W(BANK+28),0xa538000);
 }else waits++;
 U end=paints,free0=freed,rest=restored,stop=stops,previous=W(BANK+20);
 select_row(from,to,from==to?9:from,next?to:9);
 T(W(TITLE+52),0);
 if(next){
  T(started,initial+2);T(W(BANK+52),4);T(W(BANK+24),front(to,1)+74);
  if(!baseline){event(5);T(W(BANK+28),0);T(paints,end);event(4);event(5);T(W(BANK+80),0u-3);T(W(BANK+96),active);reused++;}
 }else{
  T(started,initial+1);
  if(W(BANK+52)||W(BANK+28)){ghosts++;if(advance)liveGhost++;else waitGhost++;}
  if(!baseline){
   T(W(BANK+52),0);T(W(BANK+28),0);T(W(BANK+80),0);T(stops,stop+1);
   T(freed-free0,!!advance);T(restored-rest,!!advance);
   if(advance)T(W(previous+44),1);
   event(4);event(5);T(W(BANK+52),0);T(W(BANK+28),0);late+=2;
  }else if(from!=to){
   if(!advance)event(4);
   event(5);
  }
  if(paints!=end)stray++;
 }
 F(0x8dc03f0,void(*)(U))(1);T(W(BANK+28),0);T(W(BANK+52),0);steps++;
}
int main(void){
 hook();
 for(U r=0;r<7;r++){
  for(U q=0;q<7;q++){
   trial(r,q,0,0);trial(r,q,1,0);trial(r,q,16,0);
   if(r!=q)trial(r,q,3,1);
  }
 }
 T(steps,189);T(ghosts,baseline?147:0);T(stray,baseline?126:0);
 say("WHEEL transitions=");hex(steps);say(" checks=");hex(checks);say(" failures=");hex(bad);
 say(" residual=");hex(ghosts);say(" staleDraw=");hex(stray);say(" late=");hex(late);say(" reuse=");hex(reused);
 say(" moving=");hex(liveGhost);say(" waiting=");hex(waitGhost);say("\n");
 return bad!=0;
}
