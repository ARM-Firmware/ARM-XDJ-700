/* Research presenter for the existing native bottom BPM widgets.
 * No surface, timer, allocation, custom font or tempo/frame write.
 * The native image renderer receives a stack-local copy of the fractional
 * widget for its second digit. Native traversal/parent clipping owns both
 * draws; no object or callback retains the copy after the draw returns. */
#include <stdint.h>

typedef uint32_t U;
typedef int16_t S;
#define W(a) (*(volatile U*)(a))
#define B(a) (*(volatile uint8_t*)(a))
#define F(a,t) ((t)(a))
#define PHYS(a) ((a)&0x1fffffffu)
extern U p199_bpm_read(U,U*);

volatile U p199_bpm_fraction_target
 __attribute__((section(".data.p199_bpm_target")))=0;
static struct {U root,format,native,centi,first,second,width,height;} state
 __attribute__((section(".data.p199_bpm_presenter")))={0,0,0,0,0,0,0,0};

static U ram(U p){
 U area=p&0xe0000000u,phys=PHYS(p);
 return !(p&3u)&&(area==0u||area==0x80000000u||area==0xa0000000u)&&
        phys>=0x08000000u&&phys<=0x0fffff80u;
}
static U image(U id,U *width,U *height){
 if(id>=1019u)return 0;
 const uint8_t *d=(const uint8_t*)(0x08100000u+id*44u);
 U w=*(const uint16_t*)(d+4),h=*(const uint16_t*)(d+6);
 if(d[24]!=2u||!w||w>24u||!h||h>35u)return 0;
 *width=w;*height=h;return 1;
}
/* Validate the bounded ancestry without retaining a borrowed parent pointer.
 * The native root can be a group inside a window, not necessarily type20. */
static U belongs(U child,U root){
 for(U i=0;i<8u;i++){
  if(!ram(child))return 0;
  if(PHYS(child)==PHYS(root))return 1;
  child=W(child+8u);
 }
 return 0;
}
static void visible(U child,U value){
 if(W(child+12u)!=value)
  F(W(W(child)+20u),void(*)(U,U))(child,value);
}
static void set_image(U child,U id){
 if(W(child+68u)!=id)F(0x08d20b60u,U(*)(U,U))(child,id);
}

/* Runs after the ORIGINAL08db8864, in its native GUI update context.
 * Whole digits must use floor(centi/100), not the already-rounded native
 * tenths; otherwise129.99 would become the incorrect130.99. */
void p199_bpm_present(void){
 p199_bpm_fraction_target=0;
 U native=W(0x0c0e6b74u),value,root=W(0x0e73561cu),format=W(0x0c0e6b40u);
 if(!p199_bpm_read(native,&value)||value>99999u||!ram(root)||
    (format!=1u&&format!=2u&&format!=3u))return;
 U first=format==3u?52u:59u,integer=format==3u?0x0e735214u:0x0e7351bcu;
 U fraction=format==3u?0x0e735240u:0x0e7351e8u;
 U children[5],ids[5],w=0,h=0,second=value%10u,whole=value/100u;
 ids[0]=W(fraction+((value/10u)%10u)*4u);
 ids[1]=W(fraction+second*4u);
 ids[2]=W(integer+(whole%10u)*4u);
 ids[3]=W(integer+((whole/10u)%10u)*4u);
 ids[4]=W(integer+((whole/100u)%10u)*4u);
 for(U i=0;i<5u;i++){
  children[i]=F(0x08db57b4u,U(*)(U,U))(root,first+i);
  if(!ram(children[i])||B(children[i]+4u)!=10u||
     !belongs(children[i],root)||!image(ids[i],&w,&h))return;
 }
 /* First native widget is fractional; point occupies child[first+1].
  * Verify both fractional glyphs have the same unscaled native dimensions. */
 U w2,h2;image(ids[0],&w,&h);
 if(!image(ids[1],&w2,&h2)||w!=w2||h!=h2)return;
 const S *rect=(const S*)(children[0]+24u);
 if(rect[0]<0||rect[1]<0||(U)(rect[2]-rect[0])!=w||
    (U)(rect[3]-rect[1])!=h||(U)rect[0]+2u*w>800u||
    (U)rect[1]+h>480u)return;
 /* The point keeps its original resource; ids[1] is the additional digit. */
 set_image(children[0],ids[0]);visible(children[0],1);
 visible(children[1],1);
 for(U i=2;i<5u;i++){
  set_image(children[i],ids[i]);
  visible(children[i],i==2u||whole>=(i==3u?10u:100u));
 }
 state.root=root;state.format=format;state.native=native;state.centi=value;
 state.first=ids[0];state.second=ids[1];state.width=w;state.height=h;
 __asm__ volatile("":::"memory");
 p199_bpm_fraction_target=children[0];
}

/* Called only for the fraction target by the assembly fast guard.
 * Native image renderer ABI: r4=renderer context, r5=widget.
 * Neither original widget geometry nor global native asset data is changed. */
void p199_bpm_image_draw(U context,U child){
 U value;
 if(child!=p199_bpm_fraction_target||!ram(child)||
    W(0x0e73561cu)!=state.root||W(0x0c0e6b40u)!=state.format||
    !p199_bpm_read(state.native,&value)||value!=state.centi||
    W(0x0c0e6b74u)!=state.native||!belongs(child,state.root)||
    !W(child+12u)||W(child+68u)!=state.first){
  F(0x08d255d2u,void(*)(U,U))(context,child);return;
 }
 U copy[20];for(U i=0;i<20u;i++)copy[i]=W(child+i*4u);
 S *rect=(S*)((uint8_t*)copy+24u);
 if((U)(rect[2]-rect[0])!=state.width||
    (U)(rect[3]-rect[1])!=state.height||rect[0]<0||
    (U)rect[0]+2u*state.width>800u){
  F(0x08d255d2u,void(*)(U,U))(context,child);return;
 }
 F(0x08d255d2u,void(*)(U,U))(context,child);
 rect[0]+=(S)state.width;rect[2]+=(S)state.width;copy[17]=state.second;
 F(0x08d255d2u,void(*)(U,U))(context,(U)copy);
}
