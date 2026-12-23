/* Exercise the original item classifier, secondary table, message builder
 * and UI decoder. Simulate media, history status input and service calls. */
#define main original_tests
#include "route303.c"
#undef main
static U context(U dst){for(U i=0;i<28;i++)B(dst+i)=0;B(dst)=1;return 0;}
static U key_id(U str){return H(str);}
static U matches(U ctx,U str){(void)ctx;return H(str)=='F';}
static U classify(U played,U alt,U flag){
 U state=M0+0x800;
 W(state+8)=4;B(state+13)=played;B(state+36)=flag;B(state+37)=alt;
 return F(0x08b8ea8c,U(*)(U,U,U))(CTX,CON,state)&65535;
}
int main(void){
 config();
 patch(0x08cf9748,(U)context);
 patch(0x08b9dc36,(U)no);
 patch(0x08b9bfc6,(U)matches);
 patch(0x08c4d42a,(U)key_id);
 W(CTX+0x869c)=1;W(CTX+0x868c)='F';
 U old=H(0x91c472c)=='7',miss=0,stale=0,played=0,stable=0,photo=0;
 const char *notes[]={"F#m","Gm","Fm","Bbm","F#m","Fm","Abm"};
 for(U i=0;i<7;i++)copy(tone[i],notes[i]);
 U icons[8];
 for(U j=0;j<8;j++){
    icons[j]=classify(j&1,(j>>1)&1,j>>2);
    T(icons[j],j&4?1024+((j&2)?47:4):j&1?512+((j&2)?96:91):((j&2)?47:4));
 }
 for(U pass=0;pass<1536;pass++){
    U first=pass==0?0:pass%16,mask=pass==0?78:(pass-1)%128;
    if(pass%64==0)reset(0x8ce2d00);
    server(7,first,15);
    U tab=make(7,first,pass%6);
    for(U i=0;i<7;i++){
      U j=(first+i)&15,p=tab+4+276*i,q=CTX+0xe6e0+276*i;
      H(p+4)=icons[((mask>>i)&1)|(((pass+i)&1)<<1)] | ((pass&2)?0x4000:0);
      H(q+4)=15;W(q)=300+j;
      for(U k=0;k<8;k++)H(q+20+k*2)=tone[j][k];
    }
    dispatch();
    for(U i=0;i<7;i++){
      U j=(first+i)&15,s=0x0ba37318u+0x110cu+(i+1)*544;
      U yes=(mask>>i)&1,extended=H(s+30)==0xe705 && H(s+32)==0xe706 && H(s+60)==0xe707;
      T(extended,!yes||!old);
      if(yes){played++;miss+=!extended;}else stable+=extended;
      if(!pass && !extended)photo|=1u<<i;
      if(extended){
        for(U k=0;k<40;k++){
          U got=H(s+62+2*k);stale+=got!=art[j][k];T(got,art[j][k]);if(!art[j][k])break;
        }
        for(U k=0;tone[j][k];k++)T(H(s+44+k*2),tone[j][k]);
        T(H(s+34),'0'+((field[j][8]+5)/10/1000)%10);
        U bpm=(field[j][8]+5)/10; T(H(s+36),'0'+bpm/100%10);T(H(s+38),'0'+bpm/10%10);T(H(s+40),'.');T(H(s+42),'0'+bpm%10);
        T(H(s+8),tone[j][0]=='F'?52:7);
      }else{
        T(H(s+8),tone[j][0]=='F'?52:15);
        for(U k=0;tone[j][k];k++)T(H(s+30+k*2),tone[j][k]);
      }
    }
 }
 T(live,0);T(lookups,closed);
 T(photo,old?78:0);
 say("PLAYED misses=");hex(miss);say(" played=");hex(played);say(" regular=");hex(stable);say(" photo=");hex(photo);say(" stale=");hex(stale);say(" checks=");hex(checks);say(" failures=");hex(bad);say("\n");
 return bad!=0;
}
