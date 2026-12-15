/* Test the two sides of the actual SH4 browser, not a reconstruction of
 * playlist.c. Only context, device services and storage/stream I/O are
 * provided here. The queue replicates a clean boundary between players. */
#define main usb_main
#include "route303.c"
#undef main
#define PIPE 0x0af00000u
#define HEAP 0x0af10000u
#define QUEUE 0x0af20000u
#define ME 0x0af30000u
#define COUNT 192u
static U taken[COUNT],livebuf,peakbuf,allocations,frees,deny,txn,reqs,replies,bytes,owner;
static U sent_n,read_n,qw,qr,pages,remote_rows,legacy,show_page,device,returned,request_kind;
static U old_server, page_denied, cache_hits;
static U mixed, enriched, plain, warm_queries, no_funds, missing, envs;
static U checks_for_routes,owned_names,marked;
/* Run the exact changed areas of each released image, keeping only
 * the test endpoints in common. Both references are loaded by GDB. */
static void use_image(U base){
 static const U offsets[]={0x8bbe45c,0x8bbdf04,0x8bbe41c,0x8bbe44c,0x8b8e354,0x8b8eedc,0x8b96270,0x8b9652c,
  0x8c256c8,0x8ce2d00,0x8ce2e50,0x8ce3a70,0x8b8f3a4,0x8b8f554,0x8b99b40,0x91c472c};
 for(U i=0;i<sizeof(offsets)/sizeof(offsets[0]);i++){
  U a=offsets[i];W(a)=W(base+a-0x8000000);
 }
 for(U a=0x9286a00;a<0x9289000;a+=4)W(a)=W(base+a-0x8000000);
 for(U a=0x92a1000;a<0x92a4400;a+=4)W(a)=W(base+a-0x8000000);
 T(H(0x91c472c),base==0x4000000?'2':'9');
}
static U owner_page;
static U ok(void){return 1;}
static U space(U n){
 if(deny && n==128 && owner_page){deny--;no_funds++;return 0;}
 T(n>0&&n<=308,1);
 for(U i=0;i<COUNT;i++)if(!taken[i]){
  U p=HEAP+i*320;
  taken[i]=n;allocations++;livebuf++;if(livebuf>peakbuf)peakbuf=livebuf;
  W(p+312)=0xfabc193d;
  for(U j=0;j<310;j++)B(p+j)=0xa5;
  return p;
 }
 say("exhausted\n");T(1,0);return 0;
}
static U putback(U ptr){
 if(!ptr)return 0;
 U i=(ptr-HEAP)/320;
 if(i>=COUNT){say("unexpected free ");hex(ptr);say("\n");T(1,0);return 0;}
 T(ptr,HEAP+i*320);T(W(ptr+312),0xfabc193d);
 T(taken[i]!=0,1);T(B(ptr+taken[i]),0xa5);
 taken[i]=0;frees++;livebuf--;
 for(U j=0;j<310;j++)B(ptr+j)=0xdd;
 return 0;
}
static U xfer(U addr,U n,U stream){
 T(n<2048,1);
 if(stream==1){
  T(sent_n+n<=2048,1);
  for(U j=0;j<n;j++)B(PIPE+128+sent_n++)=B(addr+j);
 }else{
  T(stream,0);T(read_n+n<=sent_n,1);
  for(U j=0;j<n;j++)B(addr+j)=B(PIPE+128+read_n++);
 }
 return 1;
}
static U number_io(U addr,U kind,U stream){
 T(kind>=15&&kind<=17,1);
 return xfer(addr,1u<<(kind-15),stream);
}
static U chars_io(U kind,U ptr,U *len,U stream){
 T(kind,38);return xfer(ptr,*len*2,stream);
}
static U bin_io(U ptr,U *len,U stream){return xfer(ptr,*len,stream);}
static U codec(U p){
 U v=0;
 W(PIPE)=0x2937f86b;W(PIPE+8)=0;W(PIPE+12)=1;sent_n=read_n=0;
 T(F(0x08ba3514,U(*)(U,U))(PIPE,p),0);
 T(F(0x08ba2eac,U(*)(U,U,U*))(PIPE,1,&v),0);
 T(v!=0,1);T(v!=p,1);T(sent_n,read_n);bytes+=sent_n;
 T(W(v),W(p));T(H(v+4),H(p+4));T(B(v+7),B(p+7));
 for(U i=0;i<B(p+7);i++){
  U type=B(p+8+i);T(type,B(v+8+i));
  U from=W(p+20+4*i),to=W(v+20+4*i);
  if(type==6){T(from,to);continue;}
  T(type,2);T(from!=to,1);
  for(U k=0;k<W(p+16+4*i);k++)T(B(from+k),B(to+k));
 }
 return v;
}
static U query2(U *err,Byte *table,Byte *index,U zero,U a,U b,Byte *op,U n,U **v){
 if((U)table==0x08079408){T(live,0);*err=0;return 0;}
 return query(err,table,index,zero,a,b,op,n,v);
}
static Ch *dynamic_db(U row,U col,Byte *flag){
 Ch *value=read1(row,col,flag);
 /* Exercise both borrowed names and original label buffers owned by
  * the sender. Distinct from the copy allocated by the receiving codec. */
 if(what=='C')return value;
 owned_names++;
 return F(0x08dfb134,Ch*(*)(Ch*))(value);
}
static U req_packet;
static U request_id(void){return W(owner_page+20);}
static U enqueue(U conn,U dev,U packet){
 (void)conn;(void)dev;
 U cmd=H(packet+4);
 T(F(0x08ba3cb4,U(*)(U))(packet)<=12,1);
 U v=codec(packet);
 if(cmd==0x3000){
   T(B(v+7),6);
   T(W(v+20),(device<<24)|(request_kind<<16)|0x301);
   T(W(v+40)>>16,legacy?0:0x4c35);
   T(W(v+40)&65535,0);
   txn=W(v);reqs++;owner_page=v;
   W(ENV+28)=v;T(qw,0);
   if(old_server)use_image(0x4000000);
   if(legacy)use_image(0x6000000);
   T(F(0x08bbdef4,U(*)(U,U))(SERVER,ENV),0);
   if(old_server)use_image(0x6000000);
   if(legacy)use_image(0x4000000);
   T(qw,2+W(v+28));
   owner_page=0;
   F(0x08ba4804,void(*)(U))(v);
 }else{
   T(cmd==0x4001||cmd==0x4101||cmd==0x4201,1);
   T(W(v),txn);
   if(cmd==0x4101){
    T(B(v+7),12);T(W(v+24),W(CELLS+20*(qw-1+W(owner_page+24))));T(W(v+52),42);T(W(v+44)&255,4);
    T(H(W(v+40)+W(v+36)-2),0);
    T((W(v+44)>>8)&255,7);
    U idx=qw-1+W(owner_page+24);
    U f=W(v+40),l=W(v+36);
    if(legacy || old_server || (page_denied && qw==1)){
     U i=0;
     do{T(H(f+2*i),art[idx][i]);}while(art[idx][i++]&&i<127);
     T(2*i,l);plain++;
    }else{
     T(l>=16&&l<=128,1);
     T(W(v+20),W(CELLS+idx*20+4));enriched++;
    }
    remote_rows++;
   }
   replies++;
   U x=QUEUE+qw*20;qw++;
   W(x+4)=1;W(x+12)=v;
 }
 if(cmd==0x3000)req_packet=packet;else F(0x08ba4804,void(*)(U))(packet);
 return 0;
}
static U dequeue(U *slot){
 if(qr>=qw){say("empty queue\n");T(1,0);return -1;}
 *slot=QUEUE+20*qr++;return 0;
}
static U warn2(U tag,U arg,U info){
 say("service ");hex(tag);say(" ");hex(arg);say(" ");hex(info);say("\n");T(1,0);return 0;
}
static void init(void){
 U restore[]={0x08bbdb40,0x08bd2fc4,0x08bd30fe,0x08bd3234,0x08b9dc36};
 U save[5][4];
 for(U i=0;i<5;i++)for(U j=0;j<4;j++)save[i][j]=W((restore[i]&~3u)+j*4);
 config();
 for(U i=0;i<5;i++)for(U j=0;j<4;j++)W((restore[i]&~3u)+j*4)=save[i][j];
 patch(0x08e120a4,(U)query2);patch(0x08bc0150,(U)request_id);
 patch(0x08c5289c,(U)space);patch(0x08c52942,(U)putback);
 patch(0x08c52b30,(U)warn2);patch(0x08c52c4e,(U)warn2);
 patch(0x08e08e74,(U)number_io);patch(0x08e08a08,(U)chars_io);
 patch(0x08e0a840,(U)bin_io);patch(0x08e09a80,(U)ok);
 patch(0x08ba6268,(U)enqueue);patch(0x08b72110,(U)dequeue);
 patch(0x08cfbeac,(U)no);patch(0x08cfbebc,(U)no);patch(0x08b3c1f2,(U)no);
 patch(0x08d1b17a,(U)no);patch(0x08d1afee,(U)no);patch(0x08c3a3e0,(U)no);patch(0x08b72312,(U)ok);patch(0x08b9245e,(U)no);
 patch(0x08cf9660,(U)no);patch(0x08b8120a,(U)ok);patch(0x08cf9748,(U)no);
 patch(0x08b844e0,(U)no);patch(0x08cfb488,(U)ok);
 patch(0x08cfb37e,(U)ok);patch(0x08cf9d10,(U)no);patch(0x08cf9e00,(U)no);
 W(0xa4fbae4)=HEAP;W(0xa4fbae8)=HEAP+320*COUNT-1;
 W(CTX+192)=ME;W(SRC+4)=1;
}
static void page(U n,U start,U side,U sub){
 U pos=start,amount=n,total=64;
 qr=qw=0;
 W(CTX)=side?2:1;W(CTX+4)=side?side-1:0;H(REQ+118)=W(CTX);
 H(REQ+120)=side?0:1;W(CTX+0x1a550+536)=n;
 U t=CTX+0xdd24;
 if(side){
  W(CTX+0x6970+4*(side-1))=CON;W(CTX+0x6998+4*(side-1))=1;
  t=CTX+0x88f0+(side-1)*0x9b8;
 }
 W(ME+8)=device;W(SRC+8)=owner;
 request_kind=side?1:6;
 H(LIST+2)=16;
 for(U i=0;i<16;i++){
   U p=CELLS+i*20;
   W(p)=100+i;W(p+4)=sub==7?field[i][5]:sub==15?field[i][20]:320;
   H(p+8)=42;B(p+12)=4;B(p+13)=sub;B(p+15)=64;
   B(p+18)=3;B(p+19)=sub==7?7:sub==15?10:0;
 }
 for(U j=0;j<9*276;j++){B(t+4+j)=0;B(CTX+0xe6e0+j)=0;}
 W(t)=W(CTX+0xe6dc)=0;
 if(side){
   typedef U (*open1)(U,U*,U,U,U*);
   returned=F(0x8b95f80,open1)(CTX,&amount,pos,0,&total);
 }else{
   typedef U (*open6)(U,U,U,U,U);
   returned=F(0x8b8ec34,open6)(CTX,n,pos,0,total);
 }
 F(0x08ba4804,void(*)(U))(req_packet);req_packet=0;
 T(returned,n);T(qw,n+2);T(qr,qw);
 T(W(t),n);T(W(CTX+0xe6dc),n);
 for(U j=0;j<n;j++){
   U p=t+4+276*j,q=CTX+0xe6e0+276*j;
   T(W(p),100+j+start);T(W(p+8),42);T(H(p+20),'S');T(H(q+4),7);
   T(W(q),sub==7?field[j+start][5]:sub==15?field[j+start][20]:320);
   T(H(q+20+((!legacy && !old_server && !(page_denied&&!j))?32:0)),field[j+start][5]?art[j+start][0]:'-');
 }
 dispatch();
 U p=MSG+130;
 T(H(MSG+128),n+1);
 for(U i=0;i<=n;i++){
  U len=H(p+12);T(len<128,1);
  if(i){
   U j=start+i-1,stage=0x0ba37318u+0x110cu+i*544;
   T(H(stage+28),len);T(H(stage+8),H(p));T(H(p),7);
   U pixels=0;
   for(U q=0;q<len&&q<127;q++){
    U c=H(stage+30+2*q);T(c,H(p+14+2*q));pixels+=c<256?B(0x08e3c8f4+c):24;
   }
   T(pixels<=301 || (len>16 && len<=63 && H(p+14)==0xe705 && H(p+16)==0xe706 && H(p+44)==0xe707),1);T(H(stage+30+len*2),0);
   if(show_page){
     say("link [");for(U k=0;k<len&&k<127;k++){char c[2]={(char)(H(p+14+2*k)>127?124:H(p+14+2*k)),0};say(c);}say("]\n");
   }
   if(!legacy && !old_server && !(page_denied&&i==1)){
    T(len>8&&len<=63,1);
    if(!fail_key&&field[j][20]){
      Ch *s=tone[j];U m=0;while(s[m])m++;
      for(U k=0;k<m;k++)T(H(p+28+k*2),s[k]);
    }else T(H(p+28),'-');
    const char *bpm[]={"138.0","139.0","140.0","140.0","141.5","143.0","143.0","999.9"};
    const char *expected=bpm[j&7];
    if(field[j][8]){
     U found=0;
     for(U x=0;x+5<=len;x++){
      U k=0;while(k<5&&H(p+14+(x+k)*2)==(U)expected[k])k++;
      found+=k==5;
     }
     T(found,1);
    }else{
     U dash=0;
     for(U x=0;x<len;x++)dash+=H(p+14+x*2)=='-';
     T(dash,3);missing++;
    }
   }else{
    U m=0;while(art[j][m]){T(H(p+14+m*2),art[j][m]);m++;}
    T(len,m);
   }
  }
  p+=14+len*2;
 }
 T(p-MSG-112,W(MSG+28));T(lookups,closed);T(livebuf,0);pages++;cases++;
}
static U want_hint,want_mask,want_limit,want_menu;
static U verify_hint(U con,U menu,U pos,U count,U filter,U total,U extra){
 T(con,CON);T(menu,want_menu);T(pos,0xae01000);T(count,want_limit);
 T(filter,83);T(total,213);T(extra,want_hint|want_mask);
 checks_for_routes++;return 316;
}
static void check_routes(void){
 U sites[]={0x8b8e354,0x8b8eedc,0x8b96270,0x8b9652c};
 U opts[]={0,1,12,65535,0x10000,0xffffffff};
 typedef U (*trigger)(U,U,U,U,U,U,U);
 patch(0x08b742b4,(U)verify_hint);
 for(U s=0;s<4;s++)for(U opt=0;opt<6;opt++)for(U count=0;count<=10;count++)for(U mode=0;mode<5;mode++){
  W(CON)=mode==4?0:SRC;W(SRC+4)=mode==1?0:1;W(CON+4)=mode==2?2:3;W(CON+8)=mode==3?2:1;
  want_menu=s<2?6:1;want_limit=count;want_mask=opts[opt];
  want_hint=!mode&&count&&count<=9&&opt<4?0x4c350000:0;marked+=want_hint!=0;
  T(F(W(sites[s]),trigger)(CON,want_menu,0xae01000,count,83,213,opts[opt]),316);
 }
 T(checks_for_routes,1320);T(marked,144);
}
int main(void){
 init();
 device=2;owner=1;show_page=1;page(7,0,0,16);show_page=0;
 U cold=artists+keys;
 for(U i=0;i<20;i++)page(7,0,0,16);
 warm_queries=artists+keys-cold;T(warm_queries,0);cache_hits=140;
 device=1;owner=2;page(7,0,1,7);page(7,1,0,16);page(7,2,2,13);page(7,7,5,15);
 const U kinds[]={7,13,15,16};
 for(device=1;device<=4;device++){
   for(owner=1;owner<=4;owner++){
    if(device==owner)continue;
    for(U i=0;i<12;i++){
     U n=1+i%7,pos=i%2?16-n:0;
     page(n,pos,i%6,kinds[i%4]);
    }
    envs++;
   }
 }
 device=2;owner=1;
 reset(0x8ce2d00);
 /* Same IDs after a list replacement must not return cached names. */
 art[0][0]='Z';tone[0][0]='D';page(7,0,0,16);
 art[0][0]='W';tone[0][0]='E';reset(0x8ce3a70);
 page(7,0,0,16);
 deny=page_denied=1;page(7,0,0,7);T(deny,0);page_denied=0;
 page(7,0,0,7);
 reset(0x8ce2e50);fail_key=1;page(7,0,0,16);fail_key=0;
 page(7,0,0,16);
 field[1][5]=field[1][8]=field[1][20]=0;page(7,0,0,16);
 field[1][5]=201;field[1][8]=13902;field[1][20]=301;
 /* A 3.02 reader sees ordinary data from the new sender. An older
  * sender must accept the request and retain the original secondary. */
 for(U i=0;i<2;i++){
  legacy=i;old_server=1-i;
  use_image(legacy?0x4000000:0x6000000);
  U before=numeric;
  page(7,0,0,7);page(7,0,1,7);
  T(before,numeric);mixed+=2;
 }
 legacy=old_server=0;use_image(0x6000000);page(7,0,0,7);
 patch(0x08e12db0,(U)dynamic_db);
 reset(0x08ce2d00);page(7,0,0,7);page(7,0,0,15);
 reset(0x08ce2e50);page(7,0,1,15);page(7,8,2,16);
 T(owned_names>28,1);
 check_routes();
 say("GUARDS tested=");hex(checks_for_routes);say(" marked=");hex(marked);say(" heap_names=");hex(owned_names);say("\n");
 T(plain,29);T(no_funds,1);T(missing,1);T(envs,12);T(enriched+plain,remote_rows);
 say("SCENARIOS pairs=");hex(envs);say(" mixed=");hex(mixed);say(" fallback=");hex(plain);
 say(" enriched=");hex(enriched);say(" warm=");hex(cache_hits);say(" name_reads=");hex(warm_queries);
 say(" missing=");hex(missing);say(" allocation_fallback=");hex(no_funds);say("\n");
 T(allocations,frees);
 say("LINK pages=");hex(pages);say(" checks=");hex(checks);say(" failures=");hex(bad);
 say(" requests=");hex(reqs);say(" replies=");hex(replies);say(" rows=");hex(remote_rows);
 say(" alloc=");hex(allocations);say(" freed=");hex(frees);say(" peak=");hex(peakbuf);say(" bytes=");hex(bytes);say("\n");
 return bad!=0;
}

