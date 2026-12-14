/* ARM panel adapter, GPL-3.0. No second settings store or device export.
 * Input runs in the menu's action dispatch, never in the audio path. */
typedef unsigned U;
typedef struct {U v[13];} Row;
#define READ(a) (*(volatile U*)(a))
#define CALL(a) ((U(*)(void))(a))()
#define ROWS ((Row*)0x091c4804)
static const unsigned char row_for[]={0,0,0,3,3,3,20,20,21,21};
static const unsigned char pick[]={0,1,2,0,1,2,0,1,0,1};
extern U p209_selected(void);
static U current(U id){
 U flags=READ(0x080f7f10);
 switch(id){
 case 0:return p209_selected()?2u:flags&1u;
 case 1:return flags&8?2:flags&6?1:0;
 case 3:return CALL(0x091bf510);
 case 20:return CALL(0x091c37c8);
 case 21:return CALL(0x091c37d4);
 default:return ~0u;
 }
}
static void put(U id,U choice){
 if(READ(0x08dd2a58)!=0x091c4804||READ(0x080f7f0c)!=0x50313953)return;
 Row *row=&ROWS[id];
 if(!row->v[5]||choice>=row->v[2]||row->v[4]!=~0u||current(id)==choice)return;
 /* Sync CURRENT before committing. Pitch and BPM use the same session
  * variables as Utility. Persistent rows submit to the ARM journal. */
 ((U(*)(Row*))row->v[6])(row);
 row->v[4]=choice;
 ((U(*)(Row*))row->v[10])(row);
 row->v[4]=~0u;
}
U arm_option(U index){return index<10?current(row_for[index]):~0u;}
void arm_pick(U option){
 if(option-5u<10u)put(row_for[option-5u],pick[option-5u]);
}
U arm_wave(void){return current(1)+1;}
void arm_color(U color){
 if(color==1||color==3||color==4)put(1,color>>1);
}
