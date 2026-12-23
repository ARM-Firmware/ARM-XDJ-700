/* Native page -> menu renderer -> indexed lookups -> presentation record.
 * Only DB storage, messaging endpoint, lookup of list object and platform
 * services are replaced. Test no renderer-derived or inferred track IDs. */
#include <stdint.h>
typedef unsigned U;
typedef uint16_t Ch;
typedef uint8_t Byte;
#define W(x) (*(volatile U*)(uintptr_t)(x))
#define B(x) (*(volatile Byte*)(uintptr_t)(x))
#define H(x) (*(volatile Ch*)(uintptr_t)(x))
#define F(x,t) ((t)(uintptr_t)(x))
#define CTX 0x0ae00000u
#define CON 0x0ae20000u
#define SRC 0x0ae30000u
#define MSG 0x0ae40000u
#define REQ 0x0ae50000u
#define LIST 0x0ae60000u
#define CELLS 0x0ae70000u
#define SERVER 0x0ae80000u
#define ENV 0x0ae90000u
#define ARGS 0x0aea0000u
#define TAB 0x0aeb0000u
#define M0 0x0aec0000u
extern void sim_write(int,const char*,unsigned);
static U cases,checks,bad,lookups,artists,keys,tracks,live,closed,tx,rx,numeric,releases,fail_db,fail_key;
static void say(const char*s){U n=0;while(s[n])n++;sim_write(1,s,n);}
static void hex(U n){char t[11]="0x00000000";for(U i=0;i<8;i++)t[2+i]="0123456789abcdef"[(n>>(28-i*4))&15];say(t);}
static void ck(U n,U a,U b){checks++;if(a!=b){if(bad<14){say("failed ");hex(n);say(" actual ");hex(a);say(" want ");hex(b);say("\n");}bad++;}}
#define T(x,y) ck(__LINE__,(x),(y))
static void patch(U a,U addr){U k=(a+11u)&~3u;H(a)=0xd000u|((k-((a+4u)&~3u))/4u);H(a+2)=0x402b;H(a+4)=9;H(a+6)=9;if(k==a+10)H(a+8)=9;W(k)=addr;}
static U no(void){return 0;}
static U list(void){return LIST;}
static Ch title[16][128],art[16][128],tone[16][32];
static U relinquish(Ch *s){
 T(((U)s>=(U)art && (U)s<(U)(art+16))||((U)s>=(U)tone && (U)s<(U)(tone+16)),1);
 releases++;
 return 0;
}
static U request(void){return W(ARGS+20);}
static U sent(U msg){rx++;T(msg,MSG);return 0;}
static U warn(U event){say("warning ");hex(event);say("\n");return 0;}
static U field[16][25];
static U what,who;
static U gen,generated,pref;
static U chosen(void){return pref;}
static U capacity(void){return 16;}
static void copy(Ch*dst,const char*src){while(*src)*dst++=(Byte)*src++;*dst=0;}
static U query(U *err,Byte *table,Byte *index,U zero,U a,U b,Byte *op,U n,U **v){
 T(live,0);T(zero,0);T(a,0);T(b,0);T(*op,'=');T(n,1);T(index[0],'i');T(table[0],'d');
 *err=0;what=table[4];who=**v;lookups++;
 if(what=='C'){tracks++;T(who>=100 && who<116,1);}
 else if(what=='A'){artists++;T(who>=200 && who<216,1);}
 else {T(what,'K');keys++;T(who>=300 && who<316,1);}
 live=TAB;
 return live;
}
static U first(U cursor,U *err){
 if(cursor==M0){*err=0;return gen++<7?M0+4:0;}
 T(cursor,TAB);*err=0;
 if((fail_db && what=='C') || (fail_key && what=='K'))return 0;
 return cursor+4;
}
static U close1(U cursor){T(cursor,live);live=0;closed++;return 0;}
static Ch *read1(U row,U col,Byte *flag){
 if(row==M0+4){*flag=0;T(col,4);return title[gen-1];}
 T(row,TAB+4);*flag=0;
 if(what=='C'){T(col,4);return title[who-100];}
 if(what=='A'){T(col,1);return art[who-200];}
 T(what,'K');T(col,1);return tone[who-300];
}
static U *read4(U row,U col){
 if(row==M0+4){T(col<25,1);return &field[gen-1][col];}
 T(row,TAB+4);T(what,'C');T(col==5||col==8||col==20,1);numeric++;
 return &field[who-100][col];
}
static U sendrow(U a,U *r){
 (void)a;U p=CELLS+20*tx;
 T(r[0],W(p));T(r[1],W(p+4));T(r[2],H(p+8));T(B((U)r+16),4);
 if(!fail_db)T(r[7],(U)title[r[0]-100]);
 if(B(p+13)==7)T(r[8],(U)art[r[1]-200]);
 if(B(p+13)==15 && !fail_key)T(r[8],(U)tone[r[1]-300]);
 T(B((U)r+17),B(p+13));T(live,0);
 tx++;return 1;
}
static U msgout(U a,U b,U c){(void)a;(void)b;(void)c;return 0;}
static void config(void){
 /* The simulator lacks P2. Mirror only the ROM literals to physical
    aliases in its RAM, never in the distributed application. */
 for(U a=0x08e2c000u;a<0x08e36000u;a+=4)
  if((W(a)&0xffff0000u)==0xa80f0000u)W(a)&=0x1fffffffu;
 for(U a=0x08b70000u;a<0x08cf0000u;a+=4)
  if((W(a)&0xfff00000u)==0xa8000000u && (W(a)&0xfffffu)>=0x76000u &&
     (W(a)&0xfffffu)<=0xb1c90u) W(a)&=0x1fffffffu;
 patch(0x08ce3a44,(U)list);
 patch(0x08bc2ec8,(U)no);
 patch(0x08ce4d68,(U)capacity);
 patch(0x08c394b4,(U)chosen);
 patch(0x08c37fd0,(U)no);
 patch(0x08c37fdc,(U)no);
 patch(0x08b357cc,(U)no);
 patch(0x08b34d36,(U)no);
 patch(0x08ba474c,(U)no);
 patch(0x08c7660e,(U)no);
 patch(0x08c52b30,(U)warn);
 patch(0x08c52942,(U)relinquish);
 patch(0x08bc0150,(U)request);
 patch(0x08e120a4,(U)query);
 patch(0x08e12c90,(U)first);
 patch(0x08e129b2,(U)close1);
 patch(0x08e12dfe,(U)read4);
 patch(0x08e12db0,(U)read1);
 patch(0x08bbdb40,(U)sendrow);
 patch(0x08bd3234,(U)msgout);
 patch(0x08bd2fc4,(U)msgout);
 patch(0x08bd30fe,(U)msgout);
 patch(0x08b923bc,(U)sent);
 patch(0x08cfa670,(U)no);
 patch(0x08cf3806,(U)no);
 patch(0x08b93842,(U)no);
 patch(0x08b96a98,(U)no);
 patch(0x08b9dc36,(U)no);
 W(0x9815c08)=CTX;
 W(CON)=SRC;W(CON+4)=3;W(CON+8)=1;W(CON+16)=1;W(SRC)=1;
 W(CTX+0x6988)=CON;W(CTX+0x69b0)=1;
 copy((Ch*)(CON+24),"ARTIST");
 W(ENV+28)=ARGS;
 W(ARGS+20)=0x10301;W(ARGS+24)=0;W(ARGS+32)=0;
 W(LIST+76)=CELLS;
 H(REQ+116)=8;H(REQ+120)=0;
 for(U i=0;i<16;i++){
   const char *names[]={"West Eleven","North Circuit","Nima","Monte Rosa","M. Luci","Studio Ovest","Riva","Long Artist & Original Collective"};
   const char *notes[]={"Em","F#m","Bm","Am","C","F","Gm","Abm"};
   const U tempi[]={13800,13902,14000,14000,14150,14300,14301,99994};
   copy(title[i],"Same Name (Original Mix)");
   copy(art[i],names[i&7]);copy(tone[i],notes[i&7]);
   field[i][0]=100+i;field[i][5]=200+i;field[i][8]=tempi[i&7];field[i][20]=300+i;
   field[i][11]=320;field[i][24]=42;
 }
}
static void server(U n,U start,U kind){
 tx=0;H(LIST+2)=n;W(ARGS+28)=n;
 for(U i=0;i<n;i++){
   U k=(i+start)&15,p=CELLS+20*i;
   W(p)=100+k;W(p+4)=kind==7?field[k][5]:kind==15?field[k][20]:320;
   H(p+8)=42;B(p+12)=4;B(p+13)=kind;B(p+15)=64;
   B(p+18)=3;B(p+19)=kind==7?7:kind==15?10:0;
 }
 F(0x08bbdef4,U(*)(U,U))(SERVER,ENV);
 T(tx,n);T(lookups,closed);T(live,0);cases++;
}
static U make(U n,U start,U side){
 W(CTX)=side?2:1;W(CTX+4)=side?side-1:0;H(REQ+118)=W(CTX);
 H(REQ+120)=side?0:1;W(CTX+0x1a550+536)=n;
 U t=CTX+0xdd24;
 if(side){
  W(CTX+0x6970+4*(side-1))=CON;W(CTX+0x6998+4*(side-1))=1;
  t=CTX+0x88f0+(side-1)*0x9b8;
 }
 W(t)=n;W(CTX+0xe6dc)=n;
 for(U i=0;i<n;i++){
   U j=(i+start)&15,p=t+4+276*i,q=CTX+0xe6e0+276*i;
   W(p)=100+j;H(p+4)=4;W(p+8)=42;H(p+14)=1;B(p+17)=0;
   for(U b=0;b<128;b++)H(p+20+b*2)=title[j][b];
   W(q)=320;H(q+4)=16;H(q+12)=0;copy((Ch*)(q+20),"320kbps");
 }
 return t;
}
static void dispatch(void){
 rx=0;W(MSG+8)=0x13bf;W(MSG+28)=0;W(MSG+2160)=0xface2026;
 F(0x8b9968c,U(*)(U,U,U))(CTX,MSG,REQ);
 T(H(MSG+112),27);T(rx,1);T(W(MSG+2160),0xface2026);
 W(0x0ba371d4u)=4;W(0x0ba371d4u+16)=1;
 F(0x8dad77c,U(*)(U,U))(MSG+130,H(MSG+128));
}
static U print_page(U n,U start,U show,U expect){
 U p=MSG+130;
 T(H(MSG+128),n+1);
 for(U i=0;i<=n;i++){
  U len=H(p+12);
  T(len<128,1);
  if(i){
   U j=(i-1+start)&15;
   U stage=0x0ba37318u+0x110cu+i*544;
   T(H(stage+28),len);T(H(stage+8),H(p));
   U pixels=0;
   for(U q=0;q<len && q<127;q++){
    U c=H(stage+30+2*q);
    T(c,H(p+14+2*q));pixels+=c<256?B(0x08e3c8f4+c):24;
   }
   T(pixels<=301 || (len>16 && len<=63 && H(p+14)==0xe705 && H(p+16)==0xe706 && H(p+44)==0xe707),1);T(H(stage+30+len*2),0);
   T(H(p),expect?7:16);
   T(W(CTX+0xe6e0+276*(i-1)),320);
   T(H(CTX+0xe6e0+276*(i-1)+20),'3');
   if(show){
    say("row [");for(U x=0;x<len;x++){char c[2]={(char)(H(p+14+2*x)>127?124:H(p+14+2*x)),0};say(c);}say("]\n");
   }
   if(expect){
     T(len>8 && len<=63,1);
     if(!fail_key && field[j][20]){
       Ch *k=tone[field[j][20]-300];U s=0;while(k[s])s++;
       for(U y=0;y<s;y++)T(H(p+28+2*y),k[y]);
     }else T(H(p+28),'-');
     if(field[j][5])T(H(p+46),art[field[j][5]-200][0]);
     else T(H(p+46),'-');
   }else T(len,7);
  }
  p+=14+len*2;
 }
 T(p-MSG-112,W(MSG+28));cases++;return p;
}
static void reset(U ptr){
 U v=W(ptr);
 /* Exercise the candidate's actual native list clear and the
    change-of-generation guard on a simulated allocated menu. */
 W(LIST+80)=0xafd837b9;H(LIST)=16;W(LIST+76)=CELLS;
 T(F(v,U(*)(U,U))(LIST,0),0);T(H(LIST+2),0);cases++;
}
static void views(U n,U start,U side,U yes){
 make(n,start,side);dispatch();print_page(n,start,0,yes);
}
static void native_list(U col,U kind){
 reset(0x8ce2d00);
 pref=col;gen=tx=0;U cursor=M0;
 U made=F(0x8c4061e,U(*)(U,U*,U,U))(0x10301,&cursor,0,3);
 T(made,7);T(H(LIST+2),7);T(gen,8);
 for(U i=0;i<7;i++){
    U p=CELLS+i*20;
    T(W(p),100+i);T(B(p+12),4);T(B(p+13),kind);T(B(p+18),3);T(H(p+8),42);
 }
 W(ARGS+28)=7;
 F(0x08bbdef4,U(*)(U,U))(SERVER,ENV);
 T(tx,7);
 views(7,0,2,1);generated++;cases++;
}
int main(void){
 config();
 server(7,0,16);
 for(U side=0;side<=5;side++){
   make(7,0,side);dispatch();print_page(7,0,side==0,1);
 }
 T(numeric,21);T(artists,7);T(keys,7);
 U cold=artists+keys;
 for(U j=0;j<20;j++){
    server(7,0,16);views(7,0,j%6,1);
 }
 T(artists+keys,cold);
 say("WARM name queries=");hex(artists+keys-cold);say(" on 140 row returns\n");
 native_list(15,16);native_list(2,7);native_list(11,15);native_list(5,13);
 T(generated,4);say("native tables=4\n");
 W(CON+16)=0;
 views(7,0,0,1);
 W(CON+16)=1;
 reset(0x8ce2d00);
 W(0x0a4fbae4)=0x02000000;W(0x0a4fbae8)=0x023f0000;
 server(7,0,16);T(releases,14);
 W(0x0a4fbae4)=W(0x0a4fbae8)=0;
 views(7,0,4,1);
 reset(0x8ce2d00);views(7,0,3,0);
 U count=artists;
 server(7,0,7);views(7,0,0,1);
 T(artists-count,7);
 reset(0x8ce2e50);views(7,0,2,0);
 count=keys;
 server(7,0,15);views(7,0,4,1);
 T(keys-count,7);
 reset(0x8ce3a70);views(7,0,1,0);
 /* Other players and non-USB sources never enrich the local menu. */
 U ctr=numeric;W(ARGS+20)=0x01010301;server(7,0,16);
 W(ARGS+20)=0x10201;server(7,0,16);T(ctr,numeric);views(7,0,0,0);
 W(ARGS+20)=0x10301;server(7,0,16);
 W(SRC+4)=1;views(7,0,0,0);W(SRC+4)=0;
 W(CON+4)=2;views(7,0,3,0);W(CON+4)=3;
 W(CON+8)=2;views(7,0,1,0);W(CON+8)=1;
 for(U i=0;i<5;i++){
   U t=make(7,0,0);
   for(U j=0;j<7;j++){
    U p=t+4+276*j;
    if(i==0)W(p)+=800;
    if(i==1)W(p+8)++;
    if(i==2)H(p+20)='X';
    if(i==3)H(p+4)=6;
    if(i==4)H(p+14)=3;
   }
   dispatch();print_page(7,0,0,0);
 }
 for(U i=0;i<84;i++){
    U n=i%7+1,k=(i<42?i:83-i)&15;
    server(n,k,16);views(n,k,i%6,1);
 }
 reset(0x8ce2e50);
 fail_db=1;server(7,0,16);views(7,0,0,0);fail_db=0;
 fail_key=1;server(7,0,16);views(7,0,0,1);fail_key=0;
 reset(0x8ce2e50);
 for(U i=0;i<7;i++){
    field[i][5]=field[i][20]=field[i][8]=0;
 }
 server(7,0,16);make(7,0,1);dispatch();print_page(7,0,0,1);
 for(U i=0;i<7;i++){
   U stage=0x0ba37318u+0x110cu+(i+1)*544;
   U signs=0;
   for(U k=0;k<H(stage+28);k++)signs+=H(stage+30+2*k)=='-';
   T(signs,3);
 }
 T(lookups,closed);
 say("ROUTE cases=");hex(cases);say(" checks=");hex(checks);say(" failures=");hex(bad);
 say(" lookups=");hex(lookups);say(" numeric=");hex(numeric);say(" releases=");hex(releases);say("\n");
 return bad!=0;
}
