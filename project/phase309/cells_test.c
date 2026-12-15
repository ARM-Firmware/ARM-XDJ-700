#define main standard_rows
#include "native303.c"
#undef main
static U visible[7],marquees;
static U label(U w,U p){W(w+48)=p;return 1;}
static U addr(U w,U i){return widget(w,i);}
static void row_case(U row,U sel,U mode,U turn){
 U f=front(row,1),t=f+42;
 U tw=widget(ROOT,H(0xe7357eau+2*(row+7))),ic=widget(ROOT,H(0xe7357ceu+2*(row+7)));
 static const char *notes[]={"Am","Bm","Dbm","C#m","Fm","E","8A","12B","-","G#","Gb","dm","F","Bb","D","Ab","C","Am"};
 W(UI)=W(UI+8)=7;W(UI+4)=W(UI+12)=sel;
 W(ST+4)=4;B(ST)=1;W(ST+24)=0;W(LINE)=~0u;
 B(f+12)=row==sel?64:0;H(f+20)=7;W(f+16)=mode==2?2:0;
 U off=mode?32:0;
 if(mode){
   H(t)=0xe705;H(t+2)=0xe706;H(t+30)=0xe707;
   for(U i=0;i<5;i++)H(t+4+i*2)="143.0"[i];
   const char *k=notes[turn%18];
   for(U i=0;i<8;i++)H(t+14+i*2)=*k?(unsigned)*k++:' ';
 }
 for(U i=0;i<47;i++)H(t+off+i*2)='A'+i%26;
 H(t+off+94)=0;
 if(turn&1)F(ICN,void(*)(U,U))(1,row);
 F(TXT,void(*)(U,U))(1,row);
 if(!(turn&1))F(ICN,void(*)(U,U))(1,row);
 T(H(tw+24),374);T(H(tw+28),mode?521:674);T(W(tw+48),t+off);
 T(H(ic+24),344);
 if(row==sel){
   U b=0x0e735ca4u;
   T(W(b+24),t+off);T(W(b+36),mode?148:301);T(W(b+32),mode?160:304);marquees++;
 }
 U id=W(ic+32);
 if(mode){
   T(id==0x1200+row||id==0x1207+row,1);
   U rec=F(0x8b29708,U(*)(U))(id);
   T(H(rec+4),336);T(H(rec+6),24);T(H(rec+16),672);T(B(rec+3),2);
   U base=W(rec+12);T(base>=0x92a1000&&base+16128<=0x92e0000,1);
   if(base<0x92a1000||base+16128>0x92e0000)return;
   U col=0,digits=0,key=0,dirty=0;
   for(U i=0;i<336*24;i++){
      U x=i%336,c=H(base+i*2);
      if(c==0xf81f || x<24)continue;
      if(x<192 || x>=331)dirty++;
      else if(x<265){digits++;if(c!=(row==sel?0:65535))dirty++;}
      else {col=c;key++;}
   }
   T(dirty,0);T(digits>50,1);T(key>=4,1);
   if(turn%18==8)T(col,row==sel?0:65535);
   else if(mode==2)T(col,row==sel?0x324:0x7e0);
   else T(col!=0&&col!=65535,1);
   F(ICN,void(*)(U,U))(1,row);
   T(W(ic+32),id);visible[row]=id;
 }else T(id,50);
 cases++;
}
int main(void){
 U saved[4];
 for(U j=0;j<4;j++)saved[j]=W(0x8db7c48+4*j);
 init();
 for(U j=0;j<4;j++)W(0x8db7c48+4*j)=saved[j];
 W(ROOT)=VT;W(VT+80)=(U)addr;W(VT+60)=(U)label;W(VT+72)=(U)yes;
 patch(0x08db5ad6u,(U)yes);patch(0x08db5e40u,(U)no);
 H(0x08dbeb06u)=0xa000u|((0x08dbeebau-0x08dbeb06u-4u)/2);
 H(0x08dbeb08u)=9;
 for(U i=0;i<32;i++)for(U j=0;j<7;j++)row_case(j,i%7,i%4==3?0:i%4==2?2:1,i+j);
 say("CELLS cases=");hex(cases);say(" checks=");hex(checks);say(" failures=");hex(bad);say(" scroll=");hex(marquees);say("\n");
 return bad!=0;
}

