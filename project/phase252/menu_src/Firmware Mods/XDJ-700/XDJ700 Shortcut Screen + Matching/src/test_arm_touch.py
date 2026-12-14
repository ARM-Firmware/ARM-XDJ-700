#!/usr/bin/env python3
"""Verify stage 4's touch handling in the SH-4 emulator (the build's own code, the firmware calls stubbed):
* sc_touch (on the touch handler's literal): outside UI mode 10 every call goes to the previous handler unchanged; in
  UI mode 10 a touch that starts above the info bar is ours (the stock region held dead) and its tile is the pending
  action at once, as on the MK2 (a tile is a key press there; its handlers act on the press: settings, MY SETTINGS LOAD
  and TRACK all act at touch-down); a launcher stays pressed while the finger is on it, a setting never
  looks pressed; the release does nothing more; a touch that starts on the info bar goes to the previous handler;
* the refresh (sc_enter): the pending action first, then each tile's button group = selected (WAVEFORM COLOR: the
  option a tap asked for until the device byte has it, else the byte) + pressed (launchers), set through
  SETGROUP(panel, group node, state) only when it changes, so a tap is drawn in one step; WAVEFORM COLOR BLUE / RGB /
  3BAND calls the stock setter FUN_08cfac26(player, USB, 1 | 3 | 4) when the stick is ready, else sets the device byte;
  with the Colored Waveforms stage in the image (syms WC_SET) through its wc_set, which then waits (task
  delay, 2 ms, at most 25 times) until the settings task has applied the value and packs the settings record (the
  colour's flash copy): the pack sees the new colour; never applied: 25 delays, then the pack (what the byte says);
  without the stage: no pack;
* the quick settings (PHASE METER TYPE 1 / 2, HOT CUE AUTO LOAD ON / SETTINGS / OFF, QUANTIZE BEAT VALUE 1/8 .. 1): the
  selected tile follows the Tweaks stage's variable (PHASE METER: only with its valid byte), a tap writes the tile's value
  (+ the valid byte) and runs the settings record packer FUN_08d69b92; without the stages (stock app) a word of its own;
* the launchers: idle while they can't act (no stick; LOAD: MY SETTINGS not loadable), LOAD / SAVE shown disabled (state
  2) then, the browse jumps not (their disabled art is not stored); taps: MY SETTINGS
  LOAD / SAVE posters (this player, USB), SEARCH = SETMODE(2) + GO_SEARCH_CATEGORY, TRACK / PLAYLIST / MATCHING the
  same with the category 4 / 5 / 26 in JKIND (which jreq takes; put back to 18 after 300 ms if it doesn't), nothing on
  a disabled one; the media name "USB" / "Not Loaded." (as the MK2) when the stick comes or
  goes, and line 2 (node 0x34) the stick's name from the media table getter FUN_08cf490a(0, USB)
  + 0 ("" without a stick), set only when it differs, at most NAME_MAX characters;
* the category jump: jreq = FUN_08db0784 with the category from JKIND (one shot), kconv / lbuild = the database task's
  type-13 handler accepting TRACK / PLAYLIST / MATCHING and building their list (the literals redirected);
* the media badge: node 0x35 shows this player's number as on the MK2, through SETIMAGE
  (FUN_08db7b58, the MK2's FUN_09523e26) with the MK2 badge of player 1..4, only when the number changes; the number
  as the stock getter FUN_08cf9520 derives it (SET+0x9c on the LINK -> SET+0xa0, else UTILITY PLAYER No. SET+0x04, AUTO
  -> SET+0xa0); any other number "1"; player 1 never calls it (the record's own "1"); every combination of the three
  words against that model; an opening keeps it (the node keeps its image);
* opening the screen (sc_open) resets the touch state and makes the next refresh set every tile.
* (syms GREY = GREY_MK2=1) the XDJ-1000MK2's page context and enable rules: the context =
  CTXV +2 / +3 (player, slot; picked at the entry by ctx_pick - verify_ctx.py - by
  the MK2's exact rule, not from record 0: sc_open writes no CTXV byte and the browse rule reads
  the engine only, checked here once, opened from BROWSE), p0 (own number -> 0), the media record (p0, slot) +0x7e
  flag (none for p0 >= 0x45 / slot >= 6), valid = player, slot and flag; bits: WAVEFORM COLOR / PLAYHEAD = valid, flag
  1, p0 0 (own media) and FUN_08cfaa94(player, slot) == 1; LOAD = valid, not FUN_08cfa630, FUN_08cf4e7e(p0, slot);
  SAVE = valid, not FUN_08cfa630, slot >= 2, FUN_08cf8e60(p0), not FUN_08cf51b0(p0, slot); TRACK / PLAYLIST /
  SEARCH / MATCHING = flag 1 (+ the record's +0x78 / +0x80 > 0 for TRACK / PLAYLIST); disabled WAVEFORM COLOR /
  PLAYHEAD tiles in state 4 and their taps ignored, every launcher shown disabled (state 2) and idle; LOAD / SAVE post
  (p0, slot); the media name by the context ("USB" / "SD" / "Not Loaded."), line 2 = FUN_08cf490a(p0, slot), the
  badge = the context's player. In the shared flow below "stick ready" = the own USB browsed (REC0 = this player, USB,
  flag 1, counts > 0), "no stick" = no source (REC0 0).
* (syms CATS = GREY_MK2_CATS) the browse jumps by the XDJ-1000MK2's category mask too
  (MASKTAB[p0][slot], cm_bits = its FUN_0951a034): SEARCH m & 0x4000, MATCHING m & 1, TRACK m & 0x40000 and +0x78 > 0,
  PLAYLIST m & 0x10000 and +0x80 > 0, all four only with flag 1: the whole truth table (flag 0 / 1 / 2 x the 16 mask
  combinations x the counts 0 / 1 x p0 0 / 2 / 0x44 x slot 2 / 3, every other table entry and record filled with the
  opposite); the shared flow's stick = the test stick's mask 0x001FE901 (every category; the CATS=own variant: a LINK
  source has every category); the stubs and the LINK walk: verify_catmask.py.
* (syms PH_SIDE = SC_PH_PLACE=media) PLAYHEAD side by side: the tile (476,137)..(595,190) split at x
  536 (PH_MID): a tap on the right segment selects LEFT, on the left one CENTER, at any y; a tap on the segment shown
  does nothing (no wp_set / ds_write); the GREY taps (disabled, LINK peer, the PEER rule's no-ops) on a named segment.
  SC_PH_PLACE=phase (research): the stacked button, any tap toggles.
usage: verify_touch.py <patched app>     (reads <patched app>.syms.json)"""
import os, sys, json, struct
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from sh4emu import CPU

B = 0x08000000
DATA_ROM, DATA_ROM_END, DATA_RAM = 0x08e36fcc, 0x08e7c0f8, 0x0e709f28
UISTATE, REGION = 0x0ba371d4, 0x0c0e75bc
GETNODE, SETGROUP, SETMODE = 0x08db57b4, 0x08db5858, 0x08dab058
DEVSET_COLOR, WF_SETTER, WF_READY = 0x0a8be93a, 0x08cfac26, 0x08cfaa94
LIVE_B10, WC_WAIT_LOOPS = 0x0a8d022a, 25          # wc_set's accepted test (the live USB block's byte 10) and its loops
FAKE = 0x0c900000
fails = 0


def check(c, m):
    global fails
    print(('  ok   ' if c else '  FAIL ') + m); fails += 0 if c else 1


syms = json.load(open(sys.argv[1] + '.syms.json'))
img = bytearray(open(sys.argv[1], 'rb').read())
entry = struct.unpack_from('<I',img,0x8d5278c-B)[0] if '--chain' in sys.argv else syms['sc_touch']
if '--chain' in sys.argv:
    assert entry==0x9232bb4
c = CPU(img)
c.ram.update({DATA_RAM + i: v for i, v in enumerate(img[DATA_ROM - B:DATA_ROM_END - B])})
log = []
TV = syms['TVARS']
tiles = syms['tiles']
G = {t[4]: i for i, t in enumerate(tiles)}       # group node -> tile index
OPT = {t[6]: i for i, t in enumerate(tiles) if t[6]}
BLUE, RGB, BAND3, PH = OPT[1], OPT[2], OPT[3], OPT[4]
TRACK = G[[tuple(s) for s in syms['node_src']].index(('mk2', 85))]
g_of = lambda i: tiles[i][4]                     # tile -> its group node
PH_WS, PH_SET = syms['PH_WS'], syms['PH_SET']
SETS, QUICK, Q0 = syms['SETTINGS'], syms['QUICK'], syms['OPT_Q0']
QT = [OPT[Q0 + k] for k in range(len(QUICK))]    # quick tile k -> tile index


def cur(name):                                   # a quick setting's value, as the refresh reads it
    var, size, flags = SETS[name]
    if size == 4:
        return c.peek32(var)
    if flags & 1 and c.rb(var + 1) != syms['PM_VALID']:
        return 0
    return c.rb(var)


L0, LAUNCH, LMASKS, LSHOW = syms['OPT_L0'], syms['LAUNCH'], syms['L_MASK'], syms['L_SHOW']
LT = {n: OPT[L0 + k] for k, n in enumerate(LAUNCH)}  # launcher name -> tile index
loadable = [0]
GREY = syms.get('GREY', False)
PTAB = 0x0a8be54c                                 # the own player number's words (q_player / FUN_08cf9520)


def own_no():
    t0, link, num = c.peek32(PTAB), c.peek32(PTAB + 0x98), c.peek32(PTAB + 0x9c)
    return num if link == 1 or t0 == 0 else t0


def avail():
    if GREY:                                     # the shared flow: "stick ready" = the own USB browsed
        v = ready[0] == 1 and own_no() != 0
        return (125 | (2 if loadable[0] == 1 else 0)) if v else 0
    return (1 if ready[0] == 1 else 0) | (2 if loadable[0] == 1 else 0)


def state(i):                                    # tile i's group state when not pressed (the model)
    o = tiles[i][6]
    if o >= L0:
        m = LMASKS[LAUNCH[o - L0]]
        return 0 if avail() & m == m or not LSHOW[LAUNCH[o - L0]] else 2
    if GREY and 1 <= o <= 4 and not avail() & 1:  # WAVEFORM COLOR / PLAYHEAD disabled
        return 4
    return int(selected(i))


def selected(i):                                 # tile i selected (the model)
    o = tiles[i][6]
    if o >= L0:
        return False
    if o >= Q0:
        n, v = QUICK[o - Q0]
        return cur(n) == v
    return {1: 1, 2: 3, 3: 4}.get(o) == c.rb(DEVSET_COLOR) or (o == 4 and c.rb(PH_WS) == 2)
ready = [0]


manual = [False]                                 # the GREY tests set REC0 / the media record themselves
REC0, MTAB = syms.get('REC0', 0), syms.get('MEDIA_TAB', 0)
CATS, MASKTAB = syms.get('CATS', '0'), syms.get('MASKTAB', 0)   # the category mask table
STICK_MASK = 0x001FE901                           # (the test stick's mask: every category of its export.pdb)


def mput(p0, slot, v):                           # MASKTAB[p0][slot]
    if MASKTAB and p0 < 0x45 and slot < 6:
        c.poke32(MASKTAB + p0 * 24 + slot * 4, v)


def mrec_at(p0, slot):
    return MTAB + p0 * 0x3fc + slot * 0xa4


def sync():                                      # the shared flow's stick <-> the MK2 context
    if not GREY or manual[0]:
        return
    on = ready[0] == 1
    c.wb(REC0 + 4, own_no() if on else 0); c.wb(REC0 + 5, 3 if on else 0)
    c.wb(syms['CTXV'] + 2, own_no() if on else 0); c.wb(syms['CTXV'] + 3, 3 if on else 0)   # (as sc_open takes it)
    m = mrec_at(0, 3)
    c.wb(m + 0x7e, 1 if on else 0); c.poke32(m + 0x78, 24 if on else 0); c.poke32(m + 0x80, 3 if on else 0)
    mput(0, 3, STICK_MASK if on else 0)          # (the mount stores it, the unmount clears it)


def run(fn, args=()):
    if fn == syms['sc_enter']:
        sync()
    c.steps = 0
    c.r[15] = 0x0fff0000
    return c.call(fn, list(args), max_steps=100_000)


def prev(cc):
    log.append(('prev', cc.r[4], cc.r[5], cc.r[6], cc.r[7])); cc.r[0] = 0


def setgroup(cc):
    log.append(('group', cc.r[4], cc.r[5] & 0xffff, cc.r[6])); cc.r[0] = 0


LABELS = {n: k for k, (n, _) in enumerate(syms['text_nodes'])}     # the browse labels' node objects
LABELOBJ = FAKE + 0x3000


def getnode(cc):
    if cc.r[4] == PANEL and (cc.r[5] & 0xffff) in LABELS:
        cc.r[0] = LABELOBJ + 0x40 * LABELS[cc.r[5] & 0xffff]
        return
    cc.r[0] = {syms['PANEL_GI']: PANEL, 0x041: DIALOG}.get(cc.r[5] & 0xffff, 0)


def wfready(cc):
    log.append(('ready', cc.r[5])); cc.r[0] = ready[0]


accept = [False]                                 # the stock setter accepted the value (it writes the live block byte)
wf_apply = [None, 0]                             # [value, task delays to go]: the settings task applies the value to the
pack_col = []                                    # device byte after that many delays (None: never); the byte per pack


setter_p = []                                    # the setter's player argument per call


def wfset(cc):
    log.append(('setter', cc.r[5], cc.r[6])); setter_p.append(cc.r[4])
    if accept[0]:
        c.write(LIVE_B10, 1, cc.r[6] & 0xff)
    cc.r[0] = 1


def setmode(cc):
    log.append(('setmode', cc.r[4])); cc.r[0] = 1


def wpset(cc):                                   # the Tweaks stage's wp_set(value): stores the option byte (and more)
    log.append(('wp_set', cc.r[4])); c.write(PH_WS, 1, cc.r[4] & 0xff); cc.r[0] = 0


def settext(cc):                                 # SetText(panel, node, UTF-16 string)
    s, a = '', cc.r[6]
    while c.read(a, 2):
        s += chr(c.read(a, 2)); a += 2
    node = cc.r[5] & 0xffff
    log.append(('text', cc.r[4], node - 0x10000 if node & 0x8000 else node, s)); cc.r[0] = 1


MREC = FAKE + 0x2000                             # the media table record of this player's USB (its name at +0)
mrec = [MREC]                                    # what FUN_08cf490a returns (0: no record)


def put_name(name):                              # the record's name field (0x40 bytes) as the media table holds it
    for k in range(0x40 // 2):
        c.write(MREC + 2 * k, 2, ord(name[k]) if k < len(name) else 0)


def mediarec(cc):                                # FUN_08cf490a(device, slot)
    log.append(('mediarec', cc.r[4], cc.r[5])); cc.r[0] = mrec[0]


def setimage(cc):                                # SETIMAGE(panel, node, image)
    node = cc.r[5] & 0xffff
    log.append(('image', cc.r[4], node - 0x10000 if node & 0x8000 else node, cc.r[6] & 0xffff)); cc.r[0] = 1


def lang2font(cc):                               # the language -> font id map (English 1 -> 0xff)
    log.append(('lang', cc.r[4])); cc.r[0] = 0xff if cc.r[4] == 1 else 0x105


def fontsel(cc):
    log.append(('font', cc.r[4])); cc.r[0] = 1


def recpack(cc):                                 # the settings record packer (writes the flash record)
    log.append(('pack',)); pack_col.append(c.rb(DEVSET_COLOR)); cc.r[0] = 0


def msloadable(cc):                              # FUN_08cf4e7e(player, slot): MY SETTINGS can be loaded
    log.append(('loadable', cc.r[4], cc.r[5])); cc.r[0] = loadable[0]


def msload(cc):
    log.append(('msload', cc.r[4], cc.r[5])); cc.r[0] = 0


def mssave(cc):
    log.append(('mssave', cc.r[4], cc.r[5])); cc.r[0] = 0


kinds, jreq_takes = [], [False]


def gosearch(cc):                                # (and the category it will carry)
    log.append(('gosearch',)); kinds.append(c.peek32(syms['JKIND'])); cc.r[0] = 1


def setmode2(cc):                                # SETMODE posts browse command 1 (MODE_CHANGE) into the one slot
    log.append(('setmode', cc.r[4])); c.poke32(syms['BCMD'], 1); cc.r[0] = 1


wake_takes = [False]


def wake(cc):                                    # set_flg(UI flag, bits): the UI task wakes (and takes the command)
    log.append(('wake', cc.r[4], cc.r[5]))
    if wake_takes[0]:
        c.poke32(syms['BCMD'], 0)
    if jreq_takes[0] and log[-2:-1] == [('gosearch',)]:
        c.poke32(syms['JKIND'], 18)              # (the receiver's jreq took the category)
    cc.r[0] = 0


def dly(cc):                                     # the task delay: meanwhile the browse task takes the command (and
    log.append(('dly', cc.r[4])); c.poke32(syms['BCMD'], 0); cc.r[0] = 0     # the settings task may apply the colour)
    if wf_apply[0] is not None:
        wf_apply[1] -= 1
        if wf_apply[1] <= 0:
            c.write(DEVSET_COLOR, 1, wf_apply[0]); wf_apply[0] = None


c.stubs.update({syms['TOUCH_PREV']: prev, SETGROUP: setgroup, GETNODE: getnode, WF_READY: wfready,
                WF_SETTER: wfset, SETMODE: setmode, syms['SETTEXT']: settext, syms['LANG2FONT']: lang2font,
                syms['FONTSEL']: fontsel, syms['REC_PACK']: recpack, syms['MS_LOADABLE']: msloadable,
                syms['MS_LOAD']: msload, syms['MS_SAVE']: mssave, syms['GO_SEARCH']: gosearch,
                syms['DLY_TSK']: dly, syms['SET_FLG']: wake, syms['SETIMAGE']: setimage,
                syms['MEDIA_REC']: mediarec})
put_name('Emulator USB')
c.poke32(syms['UI_FLAG'], 0x2a)                  # (the UI task's flag id)
busy4, savedev, prot = [0], [1], [0]             # FUN_08cfa630 / FUN_08cf8e60 / FUN_08cf51b0
if GREY:
    c.stubs.update({syms['BUSY4']: lambda cc: (log.append(('busy4',)), cc.r.__setitem__(0, busy4[0])),
                    syms['SAVE_DEV']: lambda cc: (log.append(('savedev', cc.r[4])), cc.r.__setitem__(0, savedev[0])),
                    syms['SAVE_PROT']: lambda cc: (log.append(('prot', cc.r[4], cc.r[5])), cc.r.__setitem__(0, prot[0]))})
    c.poke32(PTAB + 0x9c, 1)                     # (a player number: the context's player is this player's)
for n, (var, size, flags) in SETS.items():       # the settings as a stock record leaves them: TYPE 1 (not valid),
    c.poke32(var, 0) if size == 4 else (c.write(var, 1, 1), c.write(var + 1, 1, 0))   # rekordbox SETTING, 1 Beat
c.poke32(syms['LANGSET'] + 0x1c, 1)              # UI language: English
if PH_SET:
    c.stubs[PH_SET] = wpset
    c.write(PH_WS, 1, 1)                         # (the Tweaks stage's WS starts at CENTER)
# a fake screen stack with the panel (for the z-order step of the refresh)
PANEL, DIALOG, STACK, KIDS = FAKE, FAKE + 0x100, FAKE + 0x1000, FAKE + 0x1100
for k, o in enumerate((FAKE + 0x200, PANEL, DIALOG)):
    c.poke32(o + 8, STACK); c.poke32(KIDS + 4 * k, o)
c.poke32(STACK + 0x24, KIDS); c.write(STACK + 0x2a, 2, 3)


def tv():
    return struct.unpack('<iiii', bytes(c.rb(TV + i) for i in range(16)))


def touch(t, x, y):
    del log[:]
    c.poke32(REGION, 0x1e)
    run(entry, [t, x, y, 0x0c800000])
    return list(log)


def centre(i):
    x0, y0, x1, y1 = tiles[i][:4]
    return (x0 + x1) // 2, (y0 + y1) // 2


# ---------------------------------------------------------------- routing
c.poke32(UISTATE, 1)
ev = touch(1, *centre(RGB))
check(ev == [('prev', 1, *centre(RGB), 0x0c800000)] and tv()[0] == 0, "UI mode 1: a touch goes to the previous handler unchanged")
check(touch(0, 0, 0) == [('prev', 0, 0, 0, 0x0c800000)], "UI mode 1: the release too")
c.poke32(UISTATE, 10)
ev = touch(1, *centre(RGB))
check(ev == [] and c.peek32(REGION) == 0x1d and tv()[0] == 1 and tv()[1] == -1 and tv()[3] == RGB,
      f"UI mode 10, touch on RGB (a setting): ours, region dead, RGB pending at once, nothing pressed {tv()}")
ev = touch(1, 700, 300)
check(ev == [] and c.peek32(REGION) == 0x1d and tv()[0] == 1 and tv()[3] == RGB, f"moved off it: still ours, RGB still pending {tv()}")
ev = touch(1, 700, 400)
check(ev == [] and tv()[0] == 1, "moved onto the info bar: still ours (the touch started on the panel)")
ev = touch(0, 0, 0)
check(ev == [('prev', 0, 0, 0, 0x0c800000)] and tv() == (0, -1, 0, RGB),
      f"release: the stock handler gets it, RGB still pending (for the refresh), nothing else {tv()}")
c.poke32(TV + 12, 0xffffffff)
ev = touch(1, *centre(TRACK))
check(ev == [] and tv() == (1, TRACK, 1, TRACK), f"touch on TRACK (a launcher): pending at once, pressed while held {tv()}")
touch(1, 600, 300)
check(tv()[:3] == (1, TRACK, 0), f"moved off it: not over it (its pressed look goes) {tv()}")
touch(0, 0, 0)
check(tv() == (0, -1, 0, TRACK), f"its release: nothing more (TRACK pending since the touch) {tv()}")
c.poke32(TV + 12, 0xffffffff)
touch(1, 560, 30); touch(0, 0, 0)
check(tv() == (0, -1, 0, -1), "a touch on an empty spot of the panel: nothing pending")
ev = touch(1, 675, 367)
check(ev == [('prev', 1, 675, 367, 0x0c800000)] and tv()[0] == 2, "UI mode 10, press on the info bar (SYNC): stock")
ev = touch(1, *centre(RGB))
check(ev == [('prev', 1, *centre(RGB), 0x0c800000)], "... moving onto the panel: still stock (it started on the info bar)")
ev = touch(0, 0, 0)
check(ev == [('prev', 0, 0, 0, 0x0c800000)] and tv() == (0, -1, 0, -1), "... its release: stock, nothing pending")

# ARM 2.42 adaptation, derived from the GPL-3.0 EVO touch fixture.
# Test the panel dispatcher; real Utility calls separately exercised in GDB.
for i in range(len(tiles)):
    evt=touch(1,*centre(i))
    check(evt==[] and tv()[3]==(-1 if i==PH else i),f"panel region {i}, no pad fallback")
    touch(0,0,0)
    c.poke32(TV+12,0xffffffff)
ready[0]=1
c.poke32(PTAB,1)
c.poke32(0x080f7f0c,0x50313953)
c.poke32(0x080f7f10,7)
# Replace only the setting endpoints. The bridge and tile table stay live.
rows=[0,0,0,3,3,3,20,20,21,21]
choices=[0,1,2,0,1,2,0,1,0,1]
values={0:1,1:1,3:0,20:0,21:0}
calls=[]
def stub_init(cc):
    row=(cc.r[4]-0x091c4804)//52
    cc.poke32(cc.r[4]+12,values[row])
    cc.r[0]=0
def stub_set(cc):
    row=(cc.r[4]-0x091c4804)//52
    val=cc.peek32(cc.r[4]+16)
    values[row]=val
    flags=(values[0]>0)+(0,6,14)[values[1]]
    cc.poke32(0x080f7f10,flags)
    cc.poke32(cc.r[4]+12,val)
    calls.append((row,val))
    cc.r[0]=0
for row in values:
    base=0x091c4804+row*52
    c.stubs[c.peek32(base+24)]=stub_init
    c.stubs[c.peek32(base+40)]=stub_set
for addr,row in ((0x091bf510,3),(0x091c37c8,20),(0x091c37d4,21)):
    c.stubs[addr]=lambda cc,k=row:cc.r.__setitem__(0,values[k])
pm_get=struct.unpack_from('<I',img,0x11d012c)[0]
assert pm_get==0x091c704c  # MAIN 2.52 p209_selected; also checked against ELF and manifest
c.stubs[pm_get]=lambda cc:cc.r.__setitem__(0,int(values[0]==2))
groups={}
def refresh():
    del log[:]
    run(syms['sc_enter'],[5])
    for event in log:
        if event[0]=='group': groups[G[event[2]]]=event[3]
    assert not any(e[0] in ('prev','recpack','wfset') for e in log)
refresh()
for i,row,val in [(QT[k],rows[k],choices[k]) for k in range(10)]+[(BLUE,1,0),(BAND3,1,2),(RGB,1,1)]:
    old_count=len(calls)
    changed=values[row]!=val
    touch(1,*centre(i))
    refresh()
    check(values[row]==val and len(calls)==old_count+int(changed),f"tile {i}, action on down")
    check(groups.get(i)==1,f"tile {i}, selected on first refresh")
    touch(1,*centre(i));refresh();touch(0,0,0);refresh()
    check(len(calls)==old_count+int(changed),f"tile {i}, no duplicate on hold/release")
print('ARM_PANEL_FAILURES',fails)
assert fails==0
