/* XDJ-700 PT2: retain PM1 smoothing and keep both empty phase axes visible.
 * Native addresses refer ONLY to the SHA-256-pinned 1.15 application.
 * Integer-only implementation; API argument adapters live in phase_patch.S.
 */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
typedef unsigned long long u64;
typedef int s32;

#ifdef PM_HOST_TEST
extern void *pm_memory(u32 address);
extern void *pm_api(u32 address);
#define PTR(a) pm_memory((u32)(a))
#define API(type,a) ((type)pm_api((u32)(a)))
#else
#define PTR(a) ((void *)(a))
#define API(type,a) ((type)(a))
#endif
#define R8(a) (*(volatile u8 *)PTR(a))
#define R16(a) (*(volatile u16 *)PTR(a))
#define R32(a) (*(volatile u32 *)PTR(a))
#define FN0(a) API(u32(*)(void),a)
#define FN1(a) API(u32(*)(u32),a)
#define FN2(a) API(u32(*)(u32,u32),a)
#define FN3(a) API(u32(*)(u32,u32,u32),a)
#include "phase_settings_snapshot.h"
#define PHYSICAL(p) ((u32)(p)&0x1fffffffu)
#define RAM_PTR(p) (PHYSICAL(p)>=0x08000000u && PHYSICAL(p)<0x10000000u)
/* The first native PERFORMANCE Bars glyph starts at X473; the paired
 * NORMAL template has the same global placement. P26's canvas ended at
 * X482 and covered its first nine columns. End at X466 with a seven-pixel
 * gap. Keep the P19 left edge, row heights and cursor column unchanged. */
#define ROW_WIDTH 208u
#define ROW_HEIGHT 20u
/* NORMAL retains its physically confirmed coordinates. In PERFORMANCE,
 * the supplied P17 photo places the Bars caption below the digit-image
 * center. Apply the measured optical offset only to that smaller layout.
 * The resulting P19 geometry was confirmed on the physical player. */
#define ROW_TOP_NORMAL 116u
#define PERFORMANCE_CAPTION_OFFSET 10u
#define ROW_TOP_PERFORMANCE (8u+PERFORMANCE_CAPTION_OFFSET)
#define ROW_STEP 20u
#define ROW_AXIS 9u
#define ROW_CENTER 108u
/* Keep P10's fixed cursor column: old X=259 + left=106 + half-width=1. */
#define ROW_X (366u-ROW_CENTER)

extern u32 pm_rect(u32 surface,u32 x,u32 y,u32 size);
extern u32 pm_color(u32 surface,u32 mode,u32 color);
extern int bn_phase_draw_buffered(u32,u32,u32,u32);

typedef struct {u32 bar,elapsed;} Timing;
typedef struct {
    u32 magic,handles[2],master,anchor,anchor_valid,last_stamp,last_root,errors,last_precise,precise_valid;
    u32 last_variant,row_top,ready,smooth_stamp,smooth_elapsed;
} State;
static State state __attribute__((section(".data.pm"))) = {0x504d3138u,{0,0},0,0,0,0,0,0,0,0,2,0,0,0,0};

void *memcpy(void *dst,const void *src,unsigned long count) {
    u8 *d=dst;const u8 *s=src;
    for(unsigned long i=0;i<count;i++)d[i]=s[i];
    return dst;
}

/* Explicit division avoids a dependency on either firmware's compiler helpers. */
static u32 divide(u32 n,u32 d) {
    u32 q=0,r=0;
    if(!d)return 0;
    for(u32 i=0;i<32;i++) {
        u32 carry=r>>31;
        r=(r<<1)|(n>>31);n<<=1;q<<=1;
        if(carry || r>=d){r-=d;q|=1;}
    }
    return q;
}

static u32 divide64(u64 n,u32 d) {
    u32 hi=(u32)(n>>32),lo=(u32)n,q=0;
    if(!d || hi>=d)return 0;
    for(u32 i=0;i<32;i++) {
        u32 carry=hi>>31;
        hi=(hi<<1)|(lo>>31);lo<<=1;q<<=1;
        if(carry || hi>=d){hi-=d;q|=1;}
    }
    return q;
}

static u32 remainder(u32 n,u32 d){return d?n-divide(n,d)*d:0;}
static u32 valid_bar(u32 n){return n>=400 && n<=12000;}
/* d[0]==0 requests a slot in the native 256 x 64-byte surface pool. */
static u32 valid_surface(u32 h) {
    return h>=0x09d35764u && h<0x09d39764u && ((h-0x09d35764u)&63u)==0;
}

static void release_surfaces(u32 reset_timing) {
    for(u32 i=0;i<2;i++)if(state.handles[i]) {
        if(FN1(0x08c2da2c)(state.handles[i])==0) {
            state.handles[i]=0;state.ready&=~(1u<<i);
        }
        else state.errors++;
    }
    if(reset_timing){state.anchor_valid=0;state.precise_valid=0;state.smooth_stamp=0;}
    if(!state.handles[0] && !state.handles[1]){state.last_root=0;state.last_variant=2;}
}
static void close_surfaces(void){release_surfaces(1);}

/* 52-byte native descriptor, matching MK2 creation code and the 700 SDK. */
static u32 create_surface(u32 i) {
    u32 d[13];
    if(state.handles[i])return (state.ready>>i)&1u;
    for(u32 k=0;k<13;k++)d[k]=0;
    d[2]=(ROW_HEIGHT<<16)|ROW_WIDTH;d[3]=9;d[4]=0;d[5]=62+i;
    d[7]=ROW_X;d[8]=state.row_top+ROW_STEP*i;
    u32 result=API(u32(*)(u32*,u32*),0x08c2d510)(&state.handles[i],d);
    if(result || !valid_surface(state.handles[i])) {
        /* The caller closes both surfaces. Retain a valid returned handle
         * until native destruction succeeds, including partial creation. */
        if(!valid_surface(state.handles[i]))state.handles[i]=0;
        state.errors++;return 0;
    }
    if(API(u32(*)(u32,u32,u32),0x08c2acc0)(state.handles[i],1,8) ||
       API(u32(*)(u32,u32,u32),0x08c2acc0)(state.handles[i],1,1)) {
        state.errors++;return 0;
    }
    pm_color(state.handles[i],2,0xffff00ffu);
    pm_color(state.handles[i],3,0xff000000u);
    state.ready|=1u<<i;
    return 1;
}

static void rectangle(u32 h,u32 x,u32 y,u32 w,u32 height) {
    if(w && height && x+w<=ROW_WIDTH && y+height<=ROW_HEIGHT)pm_rect(h,x,y,(height<<16)|w);
}

static void draw_row(u32 h,Timing t,u32 row) {
    if(bn_phase_draw_buffered(h,t.bar,t.elapsed,row))return;
    pm_color(h,1,0);rectangle(h,0,0,ROW_WIDTH,ROW_HEIGHT);
    pm_color(h,1,row?0xff805100u:0xff003980u);rectangle(h,0,ROW_AXIS,ROW_WIDTH,2);
    /* Empty/invalid rows retain only their axis, without ticks or cursor. */
    if(!valid_bar(t.bar))return;
    if(valid_bar(t.bar)) {
        u32 beat=t.bar>>2;
        u32 e=remainder(t.elapsed,t.bar);
        u32 major=remainder(ROW_CENTER*20+t.bar-e,t.bar);
        u32 minor=remainder(major,beat);
        pm_color(h,1,0xff949494u);
        for(u32 m=minor;m<4320;m+=beat)rectangle(h,divide(m,20),row?0:ROW_AXIS+2,1,9);
        pm_color(h,1,0xff0000ffu);
        for(u32 m=major;m<4320;m+=t.bar) {
            u32 x=divide(m,20);
            /* Center red boundaries and the fixed cursor on the same pixel.
             * Clip the boundary at the left edge instead of unsigned wrap. */
            rectangle(h,x?x-1:0,0,x?3:2,ROW_HEIGHT);
        }
    }
    pm_color(h,1,0xffffffffu);rectangle(h,ROW_CENTER-1,0,3,ROW_HEIGHT);
}

/* Derive intra-bar position from the original beatgrid routine and current
 * playback cursor. Do not depend on the cached outbound Link timing pair. */
static u32 self_timing(Timing *out) {
    u32 beat=FN0(0x08cf99a4)();
    if(beat<1 || beat>4 || FN0(0x08cf9990)())return 0;
    FN0(0x08dff1d0)();
    u32 mode=R32(0x09d2470c);
    u32 bpm=R16(mode==1?0x09d2472c:0x09d24692);
    u32 pos=R32(mode==1?0x09d24718:0x09d24674);
    u32 index=R32(mode==1?0x09d24734:0x09d24698);
    u16 beat_no=R16(mode==1?0x09d24750:0x09d246b4);
    u32 grid=R32(0x09d246e8);
    u32 ratio=R32(0x0b6c408c),pitch_mode=R32(0x0b6c4010);
    u32 pitch=R16(mode==1?0x0b6c400e:0x0b6c3ed0);
    FN0(0x08dff264)();
    if(!RAM_PTR(grid) || bpm==0 || bpm==0xffff || beat_no<1 || beat_no>4)return 0;
    if(pitch_mode)ratio=FN1(0x08d37032)(pitch);
    if(ratio<0x40000u || ratio>0x400000u)return 0;
    u32 bar=0,elapsed=0;
    API(void(*)(u32*,u32*,u32,u32,u32,u16*,u32),0x08d4e214)
        (&bar,&elapsed,bpm,pos,index,&beat_no,grid);
    if(bar==0 || bar>48000)return 0;
    elapsed=remainder(elapsed,bar);
    out->bar=divide64((u64)bar*1048576u,ratio);
    out->elapsed=divide64((u64)elapsed*1048576u,ratio);
    return valid_bar(out->bar);
}

/* Adapter for native linked-player records (stride 0x11c, not MK2's 0x124).
 * Receives beat-packet timestamp from the matching 700 sync-state record.
 */
static Timing master_timing(u32 now) {
    Timing out={0,0};
    u32 master=FN0(0x08cfa64c)()&255u;
    if(!master || master==255 || master>=0x45)return out;
    u32 mode=FN1(0x08cf95e8)(master),beat=FN1(0x08cf7a9a)(master);
    if(beat<1 || beat>4)return out;
    u32 record=0x0a8d0150u+master*0x11cu;
    FN0(0x08dff1d0)();
    u32 present=R8(0x0a8be660u+master),play=R32(record+0x78);
    u32 bpm=R32(record+0x8c),pitch=R32(record+0x90)&0x7fffffffu;
    u32 flags=R8(record+0x113),status=R8(record+0x9d),precise=R32(record+0x118);
    u32 recv_beat=R8(0x0b6c3f24),recv_owner=R8(0x0b6c3f25),stamp=R32(0x0b6c3f44);
    FN0(0x08dff264)();
    if(!present || !(mode==0x12 || mode==0x22 ||
       (mode==1 && (play==3 || play==4 || play==5 || play==6 || play==7 || play==8))))return out;
    /* P1=0x11 is ENDED. Do not extrapolate the last linked beat at EOF. */
    u32 adjusted=(u32)(((u64)bpm*pitch)>>20);
    if(adjusted<2000 || adjusted>60000)return out;
    out.bar=divide(divide(60000000u,adjusted)*400u+500u,1000u);
    if(!valid_bar(out.bar))return (Timing){0,0};
    if(state.master!=master || !state.anchor_valid) {
        state.master=master;state.anchor=now;state.anchor_valid=1;state.last_stamp=0;state.precise_valid=0;state.smooth_stamp=0;
    }
    /* A precise position and a beat envelope arrive independently. Never
     * replace a valid precise hold/trajectory with a coarse beat estimate for
     * one frame. Raw native inbox+21 is its sender: admit only this peer. */
    if((flags&3u)==3u && precise<=out.bar) {
        /* Preserve the sample anchor between Link status packets so that a
         * playing master scrolls between packets; paused states remain fixed. */
        if(precise<=out.bar) {
            if(!state.precise_valid || precise!=state.last_precise ||
               play==5 || play==6 || play==8)state.anchor=now-precise;
            state.last_precise=precise;state.precise_valid=1;
        }
    } else if(recv_owner==master && stamp!=state.last_stamp && recv_beat>=1 && recv_beat<=4) {
        state.anchor=stamp-divide(out.bar*(recv_beat-1)+2,4);
        state.last_stamp=stamp;
    } else if((flags&1)==0) {
        if(play==5 || play==6 || play==8 ||
           (!(status&8) && FN1(0x08cf772c)(master))) {
            state.anchor=now-divide(out.bar*(beat-1)+2,4);
        } else if(now-state.anchor>out.bar)state.anchor=now;
    } else if(!(flags&4)) {
        state.anchor=now-divide(out.bar*(beat-1)+2,4);
    } else if(now-state.anchor>out.bar)state.anchor=now;
    out.elapsed=remainder(now-state.anchor,out.bar);
    /* Only the displayed remote phase is filtered. Native Link/playback data
     * and the exact packet anchor remain untouched. Blend small errors over
     * 64 ms; a large correction, a missing frame, pause or a new master snaps.
     * Circular subtraction prevents treating a bar boundary as a seek. */
    u32 running=(play==3 || play==4 || play==7) && (flags&1) && (flags&6),dt=now-state.smooth_stamp;
    if(running && state.smooth_stamp && dt<=64) {
        u32 predicted=remainder(state.smooth_elapsed+dt,out.bar);
        s32 error=(s32)out.elapsed-(s32)predicted;
        if(error>(s32)(out.bar>>1))error-=(s32)out.bar;
        if(error<-(s32)(out.bar>>1))error+=(s32)out.bar;
        if((u32)(error+80)<=160u) {
            s32 correction=error*(s32)dt/64;
            if(!correction && dt && error)correction=error>0?1:-1;
            out.elapsed=remainder(predicted+out.bar+(u32)correction,out.bar);
        }
    }
    state.smooth_stamp=running?now:0;state.smooth_elapsed=out.elapsed;
    return out;
}

static void hide_blocks(u32 root,u32 variant,u32 preserve_labels) {
    const u16 ids[2][6]={{0x15,0x0e,0x2e,0x34,0x28,0x1a},{0x13,0x0c,0x2c,0x32,0x26,0x18}};
    for(u32 i=0;i<6;i++) {
        /* The first control is native MASTER CLOCK/PLAYER, the last is
         * native PLAYER 1..4. Only the four intervening images are blocks.
         * Preserve labels in playback; suppress the whole set in overlays. */
        if(preserve_labels && (i==0 || i==5))continue;
        u32 widget=FN2(0x08db57b4)(root,ids[variant][i]);
        if(RAM_PTR(widget) && !(widget&3u) && PHYSICAL(widget)<=0x0ffffff0u && R32(widget+12)) {
            u32 vtable=R32(widget);
            if(RAM_PTR(vtable) && !(vtable&3u) && PHYSICAL(vtable)<=0x0fffffe8u) {
                u32 visibility=R32(vtable+0x14);
                if(RAM_PTR(visibility))FN2(visibility)(widget,0);
            }
        }
    }
}

/* The original collector (08dc8704..08dc877c) deliberately publishes
 * master source zero when 08cfa658 reports that THIS deck is MASTER.
 * Consequently the original phase renderer hides its MASTER control.
 * Select this deck's assigned Link number through the original getter,
 * then show that existing control with its original PLAYER1..4 frame.
 * Do not alter the Link/timing cache: it also drives the phase bars.
 * Remote PLAYER/CLOCK states remain entirely with the original renderer.
 */
static void show_local_master(u32 root,u32 variant) {
    if(FN0(0x08cfa658)()!=1)return;
    u32 player=FN0(0x08cf9548)();
    if(player<1 || player>4)return;
    u32 id=variant?0x13u:0x15u;
    u32 widget=FN2(0x08db57b4)(root,id);
    if(!RAM_PTR(widget) || (widget&3u) || PHYSICAL(widget)>0x0ffffff0u)return;
    u32 vtable=R32(widget);
    if(!RAM_PTR(vtable) || (vtable&3u) || PHYSICAL(vtable)>0x0fffffc4u)return;
    u32 image_state=R32(vtable+0x38),visibility=R32(vtable+0x14);
    if(!RAM_PTR(image_state) || !RAM_PTR(visibility))return;
    FN3(0x08db5858)(root,id,player);
    if(!R32(widget+12))FN2(visibility)(widget,1);
}

/* UI initialization (0x08dd2ba2..0x08dd2bc8) looks up GROUPS 0x194 and
 * 0x13f in the active window, then stores them in B and A respectively.
 * These groups need not equal the window returned by 0x08d1e556.
 * Native 0x08d1e55a follows parent pointers at +8 for window membership.
 * Native paint entry 0x08d22e22 skips non-window controls with +12 == 0.
 * That test must hold for the group AND every enclosing group, because
 * BROWSE can hide the playback group without replacing the active window.
 * Active windows are handled separately by the native painter (type 0x14).
 * Bound the same walk and accept cached/P2 aliases of the same pointer. */
static u32 group_in_active_window(u32 group) {
    if(!RAM_PTR(group))return 0;
    u32 window=FN1(0x08d1e556)(FN0(0x08d23c16)());
    if(!RAM_PTR(window) || (window&3u))return 0;
    for(u32 i=0;i<32;i++) {
        u32 physical=PHYSICAL(group);
        if(!RAM_PTR(group) || (group&3u) || physical>0x0ffffff0u)return 0;
        if(physical==PHYSICAL(window))return 1;
        if(!R32(group+12))return 0;
        group=R32(group+8);
    }
    return 0;
}

/* MENU can retain the playback group and selected NORMAL/PERFORMANCE
 * state while bit 3 is set. The original renderer still enables its six
 * phase widgets. Those widgets must be hidden even when custom surfaces
 * are suppressed by MENU or a modal dialog. Keep the paint guard separate
 * from structural group membership; do not alter native menu/list widgets. */
static u32 playback_visible(u32 group) {
    return !R32(0x0e7337b0) && !(R8(0x0ba39a60)&8) && group_in_active_window(group);
}

/* Original 0x08dd2af0 binds this table; 0x08dd2c0e selects its first
 * word with current_state*24. Panel 0 is group 0x13f (PERFORMANCE),
 * panel 1 is group 0x194 (NORMAL). Both groups can retain +12 != 0.
 * Reject uninitialized/foreign tables and non-playback native states. */
static u32 active_phase_variant(void) {
    u32 index=R32(0x0ba39a64),table=R32(0x0e7369fc);
    if(index>=24 || PHYSICAL(table)!=0x0e7367a8u || (table&3u))return 2;
    u32 panel=R32(table+index*24u);
    return panel<2?panel:2;
}

/* PERFORMANCE bar-count image controls are native IDs 0x1f / 0x21.
 * Their rectangle fields are set/read by the original UI at +24..+30.
 * Anchor the two axes to these rectangles when initialized and sane.
 * Add the P17-photo caption offset after validating both digit rectangles.
 * The fallback (18/38) stays entirely above its waveform at Y=64.
 * NORMAL retains the user-confirmed P10 Y=116/136. */
static u32 row_top(u32 root,u32 variant) {
    if(variant)return ROW_TOP_NORMAL;
    u32 center[2];
    for(u32 i=0;i<2;i++) {
        u32 widget=FN2(0x08db57b4)(root,0x1fu+2*i);
        if(!RAM_PTR(widget) || (widget&3u) || PHYSICAL(widget)>0x0fffffe0u)
            return ROW_TOP_PERFORMANCE;
        u32 top=R16(widget+26),bottom=R16(widget+30);
        if(bottom<=top || bottom>64 || bottom-top<8 || bottom-top>32)
            return ROW_TOP_PERFORMANCE;
        center[i]=(top+bottom)>>1;
    }
    if(center[0]<ROW_AXIS || center[0]>ROW_AXIS+24 || center[1]!=center[0]+ROW_STEP)
        return ROW_TOP_PERFORMANCE;
    return center[0]-ROW_AXIS+PERFORMANCE_CAPTION_OFFSET;
}

static void cleanup_inactive(u32 selected) {
    u32 root=selected<2?R32(selected?0x0e73614c:0x0e735fbc):0;
    if(state.handles[0] || state.handles[1]) {
        u32 live=playback_visible(state.last_root);
        if(selected!=state.last_variant || PHYSICAL(root)!=PHYSICAL(state.last_root) || !live)
            /* A real NORMAL/PERFORMANCE change may hide the outgoing group
             * before this callback. Its old visibility must not reset time. */
            release_surfaces(selected>=2 || (selected==state.last_variant && !live));
    }
}

/* No allocation/drawing from the collector. Also hide any native blocks
 * constructed/re-enabled before the local beatgrid becomes available.
 * Already hidden controls are left alone, avoiding needless redraw marks. */
void phase_watchdog(void) {
    u32 lines=custom_flags()&CUSTOM_PHASE_LINES;
    if(!lines)release_surfaces(1);
    cleanup_inactive(active_phase_variant());
    for(u32 variant=0;variant<2;variant++) {
        u32 root=R32(variant?0x0e73614c:0x0e735fbc);
        if(group_in_active_window(root) && (lines || !playback_visible(root)))hide_blocks(root,variant,playback_visible(root) && active_phase_variant()<2);
    }
}

/* Render after the stock renderer, so native visibility updates cannot
 * restore the square widgets over the new lines in the same refresh. */
static void phase_tick_variant(u32 variant) {
    u32 root=R32(variant?0x0e73614c:0x0e735fbc);
    u32 selected=active_phase_variant();
    u32 lines=custom_flags()&CUSTOM_PHASE_LINES;
    if(group_in_active_window(root) && (lines || !playback_visible(root)))hide_blocks(root,variant,playback_visible(root) && selected<2);
    cleanup_inactive(selected);
    if(variant==selected && playback_visible(root))show_local_master(root,variant);
    if(!lines){release_surfaces(1);return;}
    if(variant!=selected || !playback_visible(root)) {
        return;
    }
    Timing self={0,0};
    /* Surfaces belong to the visible layout, not to either timing source.
     * Clear even a partially computed invalid result; the master is separate. */
    if(!self_timing(&self))self=(Timing){0,0};
    /* Resize/reposition only when the native panel or Bars geometry changes.
     * Retain the Link timing anchor through a layout-only transition. */
    u32 top=row_top(root,variant);
    if((state.handles[0] || state.handles[1]) && top!=state.row_top)release_surfaces(0);
    if(state.handles[0] || state.handles[1]) {
        if(state.last_variant!=variant || state.row_top!=top)return;
    }
    state.row_top=top;
    if(!create_surface(0) || !create_surface(1)){close_surfaces();return;}
    u32 now=FN0(0x08cfbf5c)();
    Timing master=master_timing(now);
    if(!master.bar){state.anchor_valid=0;state.precise_valid=0;}
    draw_row(state.handles[0],master,0);
    draw_row(state.handles[1],self,1);
    state.last_root=root;state.last_variant=variant;
}

/* The entry hook identifies the native A/B renderer. Both groups can be
 * children of the same window, so window identity cannot select a variant. */
void phase_tick_a(void) {phase_tick_variant(0);}
void phase_tick_b(void) {phase_tick_variant(1);}
