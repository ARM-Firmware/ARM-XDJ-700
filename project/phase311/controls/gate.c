/* Called on model press after the touch dispatcher has selected a valid slot.
   The asynchronous pad manager is modeled at the point where it successfully
   posts the key bits to the native step, after accepting same-track press. */
#define ST W(0x0b6c4264u)
#define K8 W(0x08c1b8b8u)
#define KP W(0x08c1b8bcu)
#define KR W(0x08c1b8c0u)
#define KF W(0x08c1b8c4u)
#define GS W(0x091d0ff8u)
#define SQ W(0x091d0ffcu)
#define BUSY B(0x0b310424u)
#define CUR W(0x0b6c41dcu)
static volatile U nbpress,nbrel,nbstop,nbcue;
static U no_op(void){return 0;}
static U press_pad(U id){C(id,slot+1);CUR=id;nbpress++;return 0;}
static U release_pad(U id){(void)id;nbrel++;return 0;}
static U backstop(void){nbstop++;return 0;}
static U backcue(U id,U action){C(id,slot+1);C(action,1);C(nbstop,nbcue+1);nbcue++;return 0;}
static void keystep(void){F(0x080500ecu,void(*)(void))();}
static void run_gate(void){
 patch(0x08050400u,(U)no_op); /* CALL management independent */
 patch(0x08d391e6u,(U)press_pad);patch(0x08d39696u,(U)release_pad);
 patch(0x08d37952u,(U)no_op);patch(0x08d4b0d0u,(U)no_op);
 patch(0x08d37894u,(U)backstop);patch(0x08d2f500u,(U)backcue);
 for(U kind=0;kind<9;kind++) for(U k=0;k<8;k++){
  fresh(); tick(); patch(0x091cafccu,(U)eng);
  W(0x0ba371d4u)=7;REGION=0x1e;BANK=0;GATE=1;slot=k;saved_gate=0;
  nbpress=nbrel=nbstop=nbcue=presses=0;
  ST=5; BUSY=0; K8=KP=KR=KF=GS=SQ=CUR=0;
  B(0x0b6c4282u)=0;W(0x0b6c42ecu)=0;W(0x08c1a5f0u+4*(slot+1))=1;
  if(k>=4){down(1,498,260);down(0,0,0);}
  C(BANK,k>>2);
  if(kind==1||kind==2||kind==7){
   /* Hot Cue still active until the next collector pass. */
   for(U q=0;q<12;q++){down(1,30,280);down(0,0,0);}
   C(W(0x080f7f10u),7);C(REGION,0x1e);
  }
  down(1,156+(k&3)*84,260);C(presses,1);C(REGION,0x30+(k&3));
  /* Model successful posting by the asynchronous pump on the same slot. */
  if(!k&&!kind){say("PRESS ");hex(K8);hex(KR);hex(KF);hex(REGION);hex(GS);say("\n");}
  if(kind==6)down(0,0,0);else down(1,156+(k&3)*84,260);
  C(K8,2u<<slot);C(KR,0x30+(slot&3));C(KF,1);
  keystep();C(GS,1);C(SQ,k+1);C(nbpress,1);ST=3;
  if(kind!=6){keystep();C(GS,2);C(nbcue,0);}
  if(!k&&!kind){say("KEY2 ");hex(K8);hex(KR);hex(KF);hex(REGION);hex(GS);say("\n");}
  if(kind==2||kind==7)cycle(); /* change rendered mode */
  if(kind==3||kind==7){close_ui();W(0x0ba371d4u)=0;}
  if(kind==4){down(1,498,260);C(BANK,k>>2);}
  if(kind!=6)down(0,0,0);
  if(kind==5){down(1,498,260);down(0,0,0);C(BANK,1-(k>>2));}
  C(REGION,0x1e); /* real stock release path */
  if(kind==8){
   BUSY=0xff;
   for(U i=0;i<32;i++){keystep();C(GS,2);C(nbcue,0);C(nbstop,0);C(nbrel,0);}
   BUSY=0;
  }
  if(!k&&!kind){say("BEFORE ");hex(K8);hex(KR);hex(KF);hex(REGION);hex(GS);say("\n");}
  keystep();
  if(!k&&!kind){say("AFTER ");hex(K8);hex(KR);hex(KF);hex(REGION);hex(GS);say("\n");}
  C(K8,0);C(GS,0);C(nbcue,1);C(nbstop,1);C(nbrel,0);
  if(kind!=3&&kind!=7)cycle();
  for(U i=0;i<3;i++)keystep();
  C(nbcue,1);C(nbstop,1);C(nbpress,1);C(nbrel,0);C(jump_count,0);canaries();
  if(failures){say("KIND ");hex(kind);say(" slot ");hex(k);say("\n");return;}
 }
}
