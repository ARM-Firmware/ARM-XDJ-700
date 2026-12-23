/* Alternate USB and LINK in one SH4 instance without resetting the firmware
 * metadata cache in the fixture. The three stock menu clears are driven by
 * their original hooks. Only simulated service endpoints change role. */
static U addrs[]={0x08bbdb40,0x08bd2fc4,0x08bd30fe,0x08bd3234,0x08b9dc36,0x08bc0150,0x08e12db0};
static U back[7][4];
static void preserve(void){
 for(U i=0;i<7;i++)for(U j=0;j<4;j++)back[i][j]=W((addrs[i]&~3u)+j*4);
}
static U usbpages,usbrows,changes,clears;
static void remote_service(void){
 for(U i=0;i<7;i++)for(U j=0;j<4;j++)W((addrs[i]&~3u)+j*4)=back[i][j];
 W(SRC+4)=1;changes++;
}
static void local_service(void){
 patch(addrs[0],(U)sendrow);
 for(U j=1;j<=3;j++)patch(addrs[j],(U)msgout);
 patch(addrs[4],(U)no);
 patch(addrs[5],(U)request);
 patch(addrs[6],(U)read1);
 W(SRC+4)=0;W(SRC+8)=0;W(ENV+28)=ARGS;
 W(ARGS+20)=0x10301;W(ARGS+24)=W(ARGS+32)=0;
 if(usbpages)changes++;
}
static void replace(U num,U remote){
 const U reset_at[]={0x8ce2d00,0x8ce2e50,0x8ce3a70};
 reset(reset_at[(num/2)%3]);clears++;
 /* Artists, keys, IDs and art slots repeat, but values change for every playlist. */
 for(U j=0;j<16;j++){
  Ch a=(remote?'A':'a')+((j+num)%23);
  Ch k=(remote?'C':'A')+(num%2);
  art[j][0]=a;
  tone[j][0]=k;
 }
}
int main(void){
 init();preserve();
 const U subcols[]={7,13,15,16};
 for(U i=0;i<ROUNDS;i++){
  U len=1+(i%7),start=i%2?16-len:0;
  if((i%8)==0){len=7;start=0;}
  U sub=subcols[i%4],side=(i/3)%6;
  local_service();replace(i,0);
  server(len,start,sub);views(len,start,side,1);
  usbpages++;usbrows+=len;
  T(livebuf,0);T(live,0);T(closed,lookups);
  remote_service();replace(i,1);
  device=(i/32)%2+1;owner=3-device;
  if((i%2)==0)patch(addrs[6],(U)dynamic_db);
  if((i%32)==0){deny=page_denied=1;sub=7;}
  page(len,start,side,sub);
  T(deny,0);page_denied=0;
  T(livebuf,0);T(live,0);T(closed,lookups);T(frees,allocations);
  if(bad)break;
 }
 say("SOURCE usb=");hex(usbpages);say(" usbrows=");hex(usbrows);say(" link=");hex(pages);
 say(" changes=");hex(changes);say(" clears=");hex(clears);
 say(" failures=");hex(bad);say(" checks=");hex(checks);say(" requests=");hex(reqs);
 say(" replies=");hex(replies);say(" rows=");hex(remote_rows);say(" alloc=");hex(allocations);
 say(" freed=");hex(frees);say(" peak=");hex(peakbuf);say(" queries=");hex(lookups);
 say(" closed=");hex(closed);say(" fallback=");hex(no_funds);say(" plain=");hex(plain);
 say(" owned=");hex(owned_names);say("\n");
 return bad!=0;
}
