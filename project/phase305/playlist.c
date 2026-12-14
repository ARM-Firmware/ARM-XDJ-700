/* MAIN 3.05. Opt-in LINK menu rows. No tick, audio hook or added packet. */
#include <stdint.h>
typedef uint32_t U;
typedef uint16_t Ch;
typedef uint8_t Byte;
#define W(x) (*(volatile U*)(uintptr_t)(x))
#define B(x) (*(volatile Byte*)(uintptr_t)(x))
#define H(x) (*(volatile Ch*)(uintptr_t)(x))
#define FN(x,t) ((t)(uintptr_t)(x))
#define BARRIER() __asm__ volatile("":::"memory")
typedef struct {
 U fifth;
 U *record;
 U id,artist,bpm,key;
 int index;
 U list;
} Fetch;
extern void playlist_return(void);
static U number(const void *row,U field){
 const U *p=FN(0x08e12dfe,const U*(*)(const void*,U))(row,field);
 return p && !((U)p&3) ? *p : 0;
}
Ch *capture_title(const void* row,U field,Byte *flag){
 /* 08C248FA has an explicit 132-byte local frame, &flag=SP+68.
  * Check BOTH saved return PCs before accessing our own stack window.
  * The extra words live in playlist_get, never in the native cursor. */
 U sp=(U)flag-68u;
 if(row && field==4 && !(sp&3) && W(sp+88)==3 &&
    W(sp+132)==0x08ce0bd0u && W(sp+192)==(U)playlist_return){
   Fetch *f=(Fetch*)(sp+224);
   if((U)f->record==W(sp+180) && W(sp+92)==sp+172 && W(sp)){
     f->artist=number(row,5);
     f->bpm=number(row,8);
     f->key=number(row,20);
     f->id=W(sp);
   }
 }
 return FN(0x08e12db0,Ch*(*)(const void*,U,Byte*))(row,field,flag);
}
/* 24 recently resolved rows. Single producer (local dbserver).
 * The other task copies one short string or immediately takes the stock
 * path. No mutex, no polling and no borrowed string is kept here. */
enum { N=24, WIDTH=301, MAXOUT=64, ART=148, BPM=165, KEY=245 };
typedef struct {
 U serial, id, art, title, epoch;
 Ch text[MAXOUT];
} Copy;
static volatile Copy recent[N];
static volatile U head;
typedef struct {U id; Ch name[48];} Name;
typedef struct {U used[2],next[2]; Name names[2][8];} Names;
static Names local_names,remote_names;
volatile U revision,list_cookie,remote_cookie;
static U name_epoch,remote_owner;
static U tag(const Ch *p){
 /* Identical UTF-16 prefix on both sides. Never index by title alone. */
 U h=2166136261u;
 for(U i=0;i<32 && p[i];i++)h=(h^p[i])*16777619u;
 return h;
}
static U adv(Ch c){
 if(c<32 || c==127)return 0;
 return c<256 ? B(0x08e3c8f4u+c) : 24;
}
static Ch *name_for(U *r,U which,U id,Names *bank){
 if(!id || id==0xffffffffu)return 0;
 U type=which?10:7;
 /* When the second name was already fetched, prefer it unmodified. */
 const Ch *p=(const Ch*)r[8];
 U kind=B((U)r+17);
 if(r[1]!=id || (kind!=(which?15:7)) || !p || !*p)p=0;
 for(U i=0;i<bank->used[which];i++){
   Name *n=&bank->names[which][i];
   if(n->id==id)return n->name;
 }
 Name *v=&bank->names[which][bank->next[which]];
 bank->next[which]=(bank->next[which]+1)&7;
 if(bank->used[which]<8)bank->used[which]++;
 v->id=0;
 Ch *owned=0;
 if(!p){
   /* Same indexed lookup and release policy as 08CE0BBA/08CE029A.
    * Only after the original two cursors have been closed. */
   int n=FN(0x08c248fa,int(*)(U,U,Ch**,U))(type,id,&owned,(r[4]>>29)&7);
   if(n>0 && owned && !((U)owned&1))p=owned;
 }
 U i=0;
 if(p)for(;i<47 && p[i];i++)v->name[i]=p[i];
 v->name[i]=0;
 if(i)v->id=id;
 if(owned && FN(0x08bd3b72,int(*)(Ch*))(owned))
   FN(0x08c52942,void(*)(Ch*))(owned);
 return v->name;
}
typedef struct {volatile Ch *d; U used,w;} Line;
static void emit(Line *l, Ch c){
 U a=adv(c);
 if(a && l->used<MAXOUT-1 && l->w+a<=WIDTH){
   l->d[l->used++]=c;
   l->w+=a;
 }
}
static void pad(Line *l,U target){
 /* Font 24, each space advances 9 px. Round to the nearest space. */
 for(U j=0;j<28 && l->w+4<target;j++)emit(l,' ');
}
static void artist(Line *l,const Ch *s){
 if(s){
   while(*s==' ')s++;
   for(;*s;s++){
     Ch c=*s;
     if(c<32 || c==127)c=' ';
     if((c>=0xd800 && c<=0xdfff) || l->w+adv(c)>ART){
       while(l->used && l->w>ART-8)l->w-=adv(l->d[--l->used]);
       if(l->used){emit(l,'.');emit(l,'.');}
       break;
     }
     emit(l,c);
   }
 }
 if(!l->used)emit(l,'-');
}
static void tempo(Line *l,U q){
 pad(l,BPM);
 if(q<100 || q>99994){emit(l,'-');return;}
 U t=(q+5u)/10u;
 if(t>=1000)emit(l,'0'+t/1000);
 if(t>=100)emit(l,'0'+(t/100)%10);
 emit(l,'0'+(t/10)%10);
 emit(l,'.');emit(l,'0'+t%10);
}
static void tone(Line *l,const Ch *s){
 pad(l,KEY);
 U w=l->w,i=0;
 Ch k[8];
 if(s)for(;*s;s++){
   Ch c=*s;
   if(c==' ')continue;
   if(c==0x266f)c='#';
   if(c==0x266d)c='b';
   /* Do not silently drop a minor, sharp or flat suffix. */
   if(i>=8 || c<33 || c>126 || (w+=adv(c))>WIDTH){i=0;break;}
   k[i++]=c;
 }
 if(!i)emit(l,'-');
 for(U j=0;j<i;j++)emit(l,k[j]);
}
static void reset_names(Names *pool){
 pool->used[0]=pool->used[1]=pool->next[0]=pool->next[1]=0;
}
static U compact(volatile Ch *d,const Ch *a,U bpm,const Ch *k){
 Line s={d,0,0};
 artist(&s,a);tempo(&s,bpm);tone(&s,k);d[s.used]=0;
 return (s.used+1u)*2u;
}
/* A fixed 16-unit prefix belongs only to L5. Same 128-byte bound.
   Read the tail directly for the artist and the head for the two fixed cells. */
static U compose(volatile Ch *d,const Ch *a,U bpm,const Ch *k){
 for(U i=0;i<16;i++)d[i]=' ';
 d[0]=0xe705;d[1]=0xe706;d[15]=0xe707;
 Line b={d+2,0,BPM},t={d+7,0,KEY};
 tempo(&b,bpm);tone(&t,k);
 U n=16;
 if(a){
   while(*a==' ')a++;
   for(;n<63 && *a;a++){
     Ch c=*a;
     if(c>=0xd800 && c<=0xdbff){
       if(n>61 || a[1]<0xdc00 || a[1]>0xdfff)break;
       d[n++]=c;d[n++]=*++a;continue;
     }
     d[n++]=(c<32 || c==127 || (c>=0xdc00 && c<=0xdfff))?' ':c;
   }
 }
 if(n==16)d[n++]='-';
 d[n]=0;
 return (n+1)*2;
}
void accept_row(Fetch *f,U row){
 U *r=f->record;
 if(!r || r[0]!=f->id || B((U)r+16)!=4 || !r[7] || (r[7]&1) ||
    !H(r[7]) || ((r[4]>>29)&7)>1 || row>=16)return;
 if(f->list!=list_cookie){list_cookie=f->list;revision++;}
 U epoch=revision;
 if(name_epoch!=epoch){
    reset_names(&local_names);
    name_epoch=epoch;
 }
 Ch *a=name_for(r,0,f->artist,&local_names);
 Ch *k=name_for(r,1,f->key,&local_names);
 U h=head;
 volatile Copy *v=&recent[h];
 U seq=v->serial;
 v->serial=seq+1;
 BARRIER();
 v->id=r[0];v->art=r[2];v->title=tag((const Ch*)r[7]);v->epoch=epoch;
 compose(v->text,a,f->bpm,k);
 BARRIER();
 v->serial=seq+2;
 head=(h==N-1)?0:h+1;
}
/* The USB dbserver serializes its own cursor work. Keep its remote
 * name pool separate from the local UI and never index it by title.
 * The native caller still owns both original strings. Replace only
 * label two, and only on a complete message, retaining the native
 * ownership policy of 08BA4804 for the final queued string. */
void respond(U *r,U *args,U *msg){
 U owner=args[5], id=r[24];
 if(!id || id!=r[0] || id!=msg[6] || !r[7] || (r[7]&1) ||
    !H(r[7]) || msg[8]!=r[7] || msg[10]!=r[8] || (msg[11]&255)!=4 ||
    ((r[4]>>29)&7)>1 || ((args[10]>>16)!=0x4c33 && (args[10]>>16)!=0x4c35))return;
 /* Scope the LINK cache to the current native list, even if a different
  * player or menu reuses the same track IDs. */
 U list=r[28];
 if(!list)return;
 if(remote_cookie!=list || remote_owner!=owner){
   remote_cookie=list;remote_owner=owner;
   reset_names(&remote_names);
 }
 Ch *row=FN(0x08c5289c,Ch*(*)(U))(MAXOUT*sizeof(Ch));
 if(!row)return;
 Ch *a=name_for(r,0,r[25],&remote_names);
 Ch *k=name_for(r,1,r[27],&remote_names);
 U size=((args[10]>>16)==0x4c33?compact:compose)(row,a,r[26],k);
 U old=msg[10];
 msg[9]=size;
 msg[10]=(U)row;
 msg[11]=(msg[11]&~0xff00u)|0x0700u;
 if(old && old!=msg[8] && FN(0x08bd3b72,int(*)(U))(old))
    FN(0x08c52942,void(*)(U))(old);
}
/* The native 276-byte table is owned by this caller. The second table
 * starts at 0xe6e0 in both paths. Preserve record 0 (header), rows of a
 * different source, other modes, matching-key flags and original strings. */
static int current(U msg,U text,Ch *dst){
 U ctx=W(0x09815c08);
 if(!ctx || (ctx&3) || B(ctx+12) || H(msg+112)!=27)return 0;
 U n=H(msg+128);
 if(!n || n>7 || text!=ctx+0xe6e0u+276u*(n-1)+20u)return 0;
 U table,slot;
 if(W(ctx)==1){
   if(!W(ctx+0x69b0))return 0;
   table=ctx+0xdd24;slot=ctx+0x6988;
 }else if(W(ctx)==2){
   U side=W(ctx+4);
   if(side>=5 || !W(ctx+0x6998+4*side))return 0;
   table=ctx+0x88f0+0x9b8*side;slot=ctx+0x6970+4*side;
 }else return 0;
 U conn=W(slot);
 if(!conn || (conn&3) || W(conn+4)!=3 || W(conn+8)!=1)return 0;
 U src=W(conn);
 if(!src || (src&3) || W(src+4) || W(table)<n || W(table)>9)return 0;
 U p=table+4+276*(n-1);
 if((B(p+4)!=4 && B(p+4)!=47 && B(p+4)!=90) || H(p+14)>1)return 0;
 U id=W(p),art=W(p+8);
 if(!id || !H(p+20))return 0;
 U t=tag((const Ch*)(p+20)),ix=head,epoch=revision;
 for(U i=0;i<N;i++){
   ix=ix?ix-1:N-1;
   const volatile Copy *v=&recent[ix];
   U seq=v->serial;
   BARRIER();
   if(!seq || (seq&1) || v->epoch!=epoch || v->id!=id || v->art!=art || v->title!=t)continue;
   for(U j=0;j<MAXOUT;j++){
     Ch c=v->text[j];dst[j]=c;
     if(!c){
       BARRIER();
       return j && seq==v->serial && epoch==revision && W(slot)==conn && W(p)==id;
     }
   }
   break;
 }
 return 0;
}
U append_text(U msg,U icon,U aux,U cover,const Ch *original,U cap){
 Ch formatted[MAXOUT];
 if(msg && !cover && cap==127 && W(msg+28)<=2048-(14+2*MAXOUT) &&
    current(msg,(U)original,formatted)){
    original=formatted;
    if(icon!=52)icon=7;
 }
 return FN(0x08b91dbe,U(*)(U,U,U,U,const Ch*,U))(msg,icon,aux,cover,original,cap);
}
