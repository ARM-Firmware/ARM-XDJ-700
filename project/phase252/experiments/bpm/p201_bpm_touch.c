#include <stdint.h>

typedef uint32_t Word;
#define WORD(address) (*(volatile Word *)(address))
#define BYTE(address) (*(volatile uint8_t *)(address))
#define ROOT 0x0e73561cu
#define NO_PANEL UINT32_MAX

static struct {
    volatile Word hit;
    volatile Word root, panel, request;
    Word finger;
} touch __attribute__((section(".data.p201_bpm_touch"))) = {0};

extern void p201_bpm_toggle_precision(void);

/* Same playback and modal checks as the Phase Meter. The calibrated touch
 * sampler and GUI only exchange a single pending request. */
static Word panel(void)
{
    Word index = WORD(0x0ba39a64u);
    Word table = WORD(0x0e7369fcu);
    if (index >= 24u || (table & 0x1fffffffu) != 0x0e7367a8u ||
        WORD(0x0e7337b0u) || (BYTE(0x0ba39a60u) & 8u))
        return NO_PANEL;
    Word value = WORD(table + index * 24u);
    return value < 2u ? index : NO_PANEL;
}

void p202_bpm_touch_commit(Word root)
{
    Word requested = touch.request;
    if (requested) {
        Word current = panel();
        touch.request = 0;
        if (root && root == touch.root && current == touch.panel &&
            current != NO_PANEL && touch.hit)
            p201_bpm_toggle_precision();
    }
}

void p201_bpm_touch_layout(Word root, int x, int y, int width, int height)
{
    Word current = panel();
    Word hit = 0;
    if (root && current != NO_PANEL && x >= 0 && y >= 0 &&
        width > 0 && width < 128 && height > 0 && height < 64 &&
        x + width <= 800 && y + height <= 480)
        hit = (Word)x | (Word)y << 10 | (Word)width << 19 | (Word)height << 26;
    if (hit != touch.hit || root != touch.root || current != touch.panel) {
        touch.hit = 0;
        touch.root = root;
        touch.panel = current;
        touch.hit = hit;
    }
}

Word p201_bpm_touch_filter(Word active, Word x, Word y, Word raw)
{
    Word (*performance)(Word, Word, Word, Word) = (void *)0x091bf2a8u;
    if (!active) {
        Word captured = touch.finger == 2u;
        touch.finger = 0;
        return captured | performance(active, x, y, raw);
    }
    if (touch.finger == 2u)
        return 1;
    if (!touch.finger) {
        touch.finger = 1;
        Word hit = touch.hit;
        Word left = hit & 1023u, top = (hit >> 10) & 511u;
        if (hit && x - left < ((hit >> 19) & 127u) && y - top < (hit >> 26) &&
            WORD(ROOT) == touch.root && panel() == touch.panel && touch.hit == hit) {
            touch.finger = 2;
            touch.request = 1;
            return 1;
        }
    }
    return performance(active, x, y, raw);
}
