/* Run the original screen and row functions on the candidate loaded into the
   SH4 simulator. Only the SDK / language and timer endpoints are modelled. */
#include <stdint.h>
typedef unsigned U;
#define W(x) (*(volatile U*)(uintptr_t)(x))
#define B(x) (*(volatile uint8_t*)(uintptr_t)(x))
#define H(x) (*(volatile uint16_t*)(uintptr_t)(x))
#define F(x,t) ((t)(uintptr_t)(x))
#define ST 0x0ba39a60u
#define UI 0x0e7369e8u
#define FRONT 0x0ba39ab4u
#define ROOT 0x0a530000u
#define VT 0x0a533800u
#define LINE 0x0ba6ae84u
#define TOP 0x08dc04acu
#define TXT 0x08dbe51au
#define ICN 0x08dbe326u
#define COLS 0x0e735924u
#define META 0x0e735a20u
extern void sim_write(int,const char*,unsigned);
static U cases,checks,bad,background,calls,drawable=1;
static void say(const char*s){U n=0;while(s[n])n++;sim_write(1,s,n);}
static void hex(U n){char t[11]="0x00000000";for(U i=0;i<8;i++)t[2+i]="0123456789abcdef"[(n>>(28-i*4))&15];say(t);}
static void ck(U n,U a,U b){checks++;if(a!=b){if(bad<10){say("failed ");hex(n);say(" actual ");hex(a);say(" want ");hex(b);say("\n");}bad++;}}
#define T(x,y) ck(__LINE__,(x),(y))
static void patch(U a,U addr){U k=(a+11u)&~3u;H(a)=0xd000u|((k-((a+4u)&~3u))/4u);H(a+2)=0x402b;H(a+4)=9;H(a+6)=9;if(k==a+10)H(a+8)=9;W(k)=addr;}
static U widget(U base,U id){T(base,ROOT);T(id<69,1);return ROOT+128*(id+1);}
static U yes(void){return 1;}
static U no(void){return 0;}
static U vis(U w,U value){W(w+36)=value;return 0;}
static U art(U id){return (id==10 || !drawable)?0xffffffffu:50;}
static U image(U root,U id,U val){T(root,ROOT);if(id==68){background=val;calls++;}return 1;}
static U icon(U root,U id,U value){U w=widget(root,id);W(w+32)=value;return value!=0xffffffffu;}
static void init(void){
 for(U i=0;i<0x1310;i++)B(0x0e7357b8u+i)=B(0x08e6285cu+i);
 W(0x0e7357b8u)=ROOT;
 W(UI+20)=W(0x08dd2db8u);
 W(UI+24)=W(0x08dd2dc8u);
 W(UI+28)=W(0x08dd2dbcu);
 T(W(UI+20),0x0922fb14u);T(W(UI+24),COLS);T(W(UI+28),META);
 W(VT+20)=(U)vis;
 for(U id=0;id<=68;id++){
   U w=widget(ROOT,id),a=W(0x08e392d4u+id*4)-0x0e709f28u+0x08e36fccu;
   W(w)=VT;W(w+60)=0xace0deadu;
   W(w+24)=W(a+8);W(w+28)=W(a+12);
 }
 W(0x0e7357bc)=7;W(0x0c0e6af4+28)=7;
 patch(0x08db57b4u,(U)widget);
 patch(0x08db7ec4u,(U)art);
 patch(0x08db7b58u,(U)icon);
 patch(0x08db7c4au,(U)yes);
 patch(0x08db580au,(U)image);
 patch(0x08db5a8cu,(U)yes);
 patch(0x08d21514u,(U)yes);
}
static U front(U row,U col){return FRONT+col*0x110c+(row+1)*544;}
static void screen(U mode,U bg){
 W(ST+4)=mode;B(ST)=17;W(0x0e735d18u)=~0u;calls=0;background=0;
 F(TOP,U(*)(U,U,U,U))(0,0,0,0);
 T(calls,1);T(background,bg);
 B(ST)=0;F(TOP,U(*)(U,U,U,U))(0,0,0,0);T(calls,1);
 B(ST)=17;F(TOP,U(*)(U,U,U,U))(0,1,0,0);T(calls,1);
 cases+=3;
}
static void page(U mode,U n,U sel,U flags,U alt,U old){
 W(ST+4)=mode;B(ST)=flags;W(ST+24)=0;W(LINE)=~0u;
 W(UI)=n;W(UI+4)=sel;W(UI+8)=n;W(UI+12)=sel;
 for(U row=0;row<7;row++)for(U col=0;col<2;col++){
   U e=front(row,col),i=col*7+row,w=widget(ROOT,H(0xe7357eau+2*i));
   U iw=widget(ROOT,H(0xe7357ceu+2*i));
   B(e+12)=0;H(e+20)=alt==1?10:col?16:4;
   drawable=alt!=2;
   W(w+36)=W(iw+36)=~0u;
   F(TXT,void(*)(U,U))(col,row);
   F(ICN,void(*)(U,U))(col,row);
   T(W(w+60),0xace0deadu);T(W(iw+60),0xace0deadu);
   if(row>=n || (col&&mode==3)){
     T(W(w+36),0);T(W(iw+36),0);continue;
   }
   U left=col?(old?518:374):128;
   if(alt)left-=30-(col&&(flags&8)?3:0);
   U right=col?674:(flags&8)?318:(mode==4?(old?462:318):678);
   T(H(w+24),left);T(H(w+28),right);
   T(H(w+26),33+30*row);T(H(w+30),57+30*row);
   if(!alt){
     T(H(iw+24),col?(old?488:344):98);
     T(H(iw+26),33+30*row);
     T(H(iw+24)+30,left);
   }
   if(mode==4&&col)T(H(widget(ROOT,H(0xe7357eau+2*row))+28)+8u<=left,1);
 }
 cases++;
}
/* Allow the app to create its own running-text descriptors from the real
   widget bounds. Return to the epilogue before the font/GPU interface. */
static void marquee(U old){
 patch(0x08db5ad6u,(U)yes);
 patch(0x08db5e40u,(U)no);
 T(H(0x08dbeb06u),0x4d0b);
 H(0x08dbeb06u)=0xa000u|((0x08dbeebau-0x08dbeb06u-4u)/2);
 H(0x08dbeb08u)=9;
 W(UI)=7;W(UI+8)=7;
 for(U noart=0;noart<4;noart++)for(U row=0;row<7;row++){
  W(UI+4)=row;W(UI+12)=row;W(ST+4)=4;B(ST)=1;W(ST+24)=0;W(LINE)=~0u;
  for(U col=0;col<2;col++){
   U e=front(row,col),bank=0x0e735c30u+116*col;
   B(e+12)=0x40;H(e+20)=col?16:4;
   drawable=!(noart&(1u<<col));
   W(bank+32)=W(bank+36)=W(bank+40)=0x74747474u;
   F(TXT,void(*)(U,U))(col,row);
   U expected=(col?(old?157:301):(old?335:191))+(drawable?0:30);
   T(W(bank+24),e+42);T(W(bank+36),expected);
   T(W(bank+32),(expected+16)&~15u);T(W(bank+40),30);
   T(W(bank+20),widget(ROOT,H(0xe7357eau+2*(row+7*col))));
   B(e+12)=0;
  }
  U stride=W(0xe735c30u+32)+W(0xe735c30u+116+32);
  T(stride,496+32*(!!(noart&1)+!!(noart&2)));
  cases++;
 }
}
int main(void){
 init();
 U old=H(0x091c472a)==48 && H(0x091c472c)==49;
 screen(1,847);screen(4,849);screen(3,847);screen(0,851);screen(4,849);
 for(U n=0;n<=7;n++)for(U sel=0;sel<(n?n:1);sel++)
 for(U f=0;f<2;f++)for(U v=0;v<3;v++){
   page(4,n,sel,1+(f<<3),v,old);
   page(3,n,sel,1+(f<<3),v,old);
 }
 for(U i=0;i<210;i++){
   page(4,7,(i/7)&1?6-i%7:i%7,1,i%3,old);
   if(i%7==6)page(3,7,0,1,0,old);
 }
 marquee(old);
 say("ROWS cases=");hex(cases);say(" checks=");hex(checks);say(" failures=");hex(bad);say("\n");
 return bad!=0;
}
