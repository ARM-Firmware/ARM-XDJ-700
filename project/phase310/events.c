/* Check the native dispatcher's exact event routing. No SDK drawing. */
#define main baseline_main
#include "page_base.c"
#undef main
#define BANK 0x0e735ca4u
static U begins,ticks,channel,stops,columns;
static void start_cb(U a,U b){(void)a;begins++;channel=b;}
static void tick_cb(U a,U b){(void)a;ticks++;channel=b;}
static void stop_cb(U b){T(b,1);stops++;}
static void paint_cb(void){columns++;}
int main(void){
 init();
 F(0x8dc047c,void(*)(void))();
 T(W(BANK),4);T(W(BANK+8),5);
 patch(0x8dbfd24,(U)start_cb);patch(0x8dc0118,(U)tick_cb);
 patch(0x8dbdb30,(U)paint_cb);patch(0x8dc03f0,(U)stop_cb);
 W(ST+4)=4;W(ST+12)=2;B(ST)=1;W(ST+24)=0;
 for(U i=0;i<7;i++)for(U kind=0;kind<3;kind++){
  U t=front(i,1),owner=kind==0?t+74:kind==1?t+42:0;
  W(BANK+24)=owner;
  for(U id=0;id<=5;id+=id?1:4){
   W(BANK+52)=id;
   for(U e=2;e<=5;e++){
    U a=begins,b=ticks;channel=99;
    F(0x8dc0cce,void(*)(U,U,U))(0,0,e);
    U send=(e<4||kind!=0||e==id);
    T(begins-a,send&&(e==2||e==4));T(ticks-b,send&&(e==3||e==5));
    T(channel,send?(e>=4):99);cases++;
   }
  }
  for(U k=0;k<8;k++){
   W(BANK+52)=5;
   W(UI+4)=i;W(UI+12)=i;
   W(0xba6ae7c)=k==1?7:i;W(0xba6ae80)=k==2?7:i;
   W(0xba6ae84)=k==3?3:4;W(0xba6ae88)=k==4?3:2;
   B(FRONT+4364)=k==5?4:k>=6?16:0;B(t+12)=k==6?4:0;
   U n=stops,c=columns;
   F(W(0x8dc0c70),void(*)(void))();
   T(stops-n,kind==0&&k>0&&k<7);T(columns-c,1);cases++;
  }
 }
 say("EVENTS cases=");hex(cases);say(" checks=");hex(checks);say(" failures=");hex(bad);say(" stops=");hex(stops);say("\n");
 return bad!=0;
}
