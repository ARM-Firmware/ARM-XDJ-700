/* Render inside the native BPM digit cells. The actual paint callback
 * supplies the translated touch position, independently of BPM availability. */
#include <stdint.h>

typedef uint32_t Word;
typedef int16_t Short;
typedef struct { Short left, top, right, bottom; } Rect;

#define W(address) (*(volatile Word *)(address))
#define B(address) (*(volatile uint8_t *)(address))
#define S(address) (*(volatile Short *)(address))
#define F(address, type) ((type)(address))
#define ROOT 0x0e73561cu
#define FORMAT 0x0c0e6b40u
#define NATIVE_BPM 0x0c0e6b74u
#define OMIT UINT32_MAX
#define TRANSPARENT 0xf81fu

extern Word p199_bpm_read(Word, Word *);
extern void p202_bpm_touch_commit(Word);
extern void p201_bpm_touch_layout(Word, int, int, int, int);

volatile Word p200_bpm_widgets[4] __attribute__((section(".data.p200_bpm_widgets"))) = {0};
/* Resolver substitution is scoped to the actual widget in the native
 * renderer's r12. The rest of the native image table is untouched. */
volatile Word p202_bpm_sprite_owner __attribute__((section(".data.p202_bpm_owner"))) = 0;
Word p202_bpm_sprite[11] __attribute__((section(".data.p202_bpm_sprite"))) = {0};
static uint16_t pixels[16 * 20] __attribute__((section(".data.p202_bpm_pixels"), aligned(32))) = {0};

static struct {
    Word root, window, format, valid, centi, first, second;
    Word original[4], image[4];
} state __attribute__((section(".data.p202_bpm_state"))) = {0};

static int ram(Word address)
{
    Word area = address & 0xe0000000u;
    Word physical = address & 0x1fffffffu;
    return !(address & 3u) && (area == 0 || area == 0x80000000u || area == 0xa0000000u) &&
           physical >= 0x08000000u && physical <= 0x0fffff80u;
}

static Word owning_window(Word widget, Word root)
{
    int saw_root = 0;
    for (Word depth = 0; depth < 16 && ram(widget); ++depth) {
        Word type = B(widget + 4u);
        if (widget == root)
            saw_root = 1;
        if (type == 20u)
            return saw_root ? widget : 0;
        if (type == 17u)
            return 0;
        widget = W(widget + 8u);
    }
    return 0;
}

static const uint16_t *fraction_pixels(Word id)
{
    if (id >= 1019u)
        return 0;
    const uint8_t *desc = (const uint8_t *)(0x08100000u + 44u * id);
    if (desc[24] != 2u || *(const uint16_t *)(desc + 4u) != 16u ||
        *(const uint16_t *)(desc + 6u) != 20u)
        return 0;
    Word offset = *(const Word *)(desc + 32u);
    if (offset & 1u || offset > 0x00a29700u - 640u)
        return 0;
    return (const uint16_t *)(0x08100000u + offset);
}

static uint16_t zero_pixel(const uint16_t *source, Word column)
{
    Word sum = 0;
    for (Word y = 0; y < 2; ++y)
        for (Word tap = column ? 0u : 1u; tap < 3u; ++tap) {
            Word color = source[y * 16u + column + tap - 1u];
            if (color != TRANSPARENT) {
                Word channels = (color & 0xf81fu) | ((color & 0x07e0u) << 16);
                sum += channels << (tap == 1u);
            }
        }
    /* Center-weighted horizontal coverage, averaged across two source rows.
     * Keep the native color key where the covered pixels contribute nothing. */
    sum >>= 3;
    Word color = (sum & 0xf81fu) | ((sum >> 16) & 0x07e0u);
    return color ? (uint16_t)color : TRANSPARENT;
}

/* Compose inside the original 16x20 image. 7 columns and a one-pixel gap
 * preserve the native digit silhouettes and leave the adjacent dot intact. */
static int prepare_sprite(Word first, Word second, Word native, Word zero)
{
    const uint16_t *a = fraction_pixels(first), *b = fraction_pixels(second);
    const Word *original = F(0x08b29708u, const Word *(*)(Word))(native);
    if (!a || !b || !original || !fraction_pixels(native))
        return 0;
    if (!p202_bpm_sprite[3])
        for (Word i = 0; i < 16u * 20u; ++i)
            pixels[i] = TRANSPARENT;
    for (Word i = 0; i < 11; ++i)
        p202_bpm_sprite[i] = original[i];
    static const uint8_t rows[14] = {1, 2, 3, 5, 6, 7, 9, 10, 11, 13, 14, 15, 17, 18};
    static const uint8_t zero_rows[14] = {0, 1, 3, 4, 6, 7, 9, 10, 11, 13, 14, 16, 17, 18};
    int first_zero = first == zero, second_zero = second == zero;
    for (Word y = 0; y < 14; ++y) {
        const uint16_t *source_a = a + 16u * (first_zero ? zero_rows[y] : rows[y]);
        const uint16_t *source_b = b + 16u * (second_zero ? zero_rows[y] : rows[y]);
        uint16_t *target = pixels + 16u * (y + 5u);
        for (Word x = 0; x < 7; ++x) {
            target[x] = first_zero ? zero_pixel(source_a, 2u * x) : source_a[2u * x];
            target[x + 8u] = second_zero
                ? (first_zero ? target[x] : zero_pixel(source_b, 2u * x))
                : source_b[2u * x];
        }
    }
    for (Word i = 0; i < 16u * 20u; i += 16u)
        __asm__ volatile ("ocbwb @%0" : : "r"(pixels + i) : "memory");
    p202_bpm_sprite[3] = (Word)pixels;
    return 1;
}

static void update_widgets(Word root, Word first)
{
    /* The group can outlive individual widgets. Native lookup is repeated
     * after an invalid anchor instead of reusing stale group data. */
    for (Word slot = 0; slot < 4; ++slot) {
        Word widget = F(0x08db57b4u, Word (*)(Word, Word))(root, first + (slot ? slot + 1u : 0));
        if (!ram(widget) || B(widget + 4u) != 10u || !owning_window(widget, root))
            widget = 0;
        p200_bpm_widgets[slot] = widget;
    }
}

void p200_bpm_update(void)
{
    Word root = W(ROOT), format = W(FORMAT);
    Word window = owning_window(root, root);
    p202_bpm_touch_commit(window ? root : 0);
    Word was_valid = state.valid;
    state.valid = 0;
    if (!window) {
        p200_bpm_widgets[0] = 0;
        p201_bpm_touch_layout(0, 0, 0, 0, 0);
        return;
    }

    if (state.root != root || state.window != window || state.format != format ||
        !ram(p200_bpm_widgets[0]) || owning_window(p200_bpm_widgets[0], root) != window)
        update_widgets(root, format == 3u ? 52u : 59u);
    state.root = root;
    state.window = window;
    state.format = format;

    Word native = W(NATIVE_BPM), centi;
    if (!p200_bpm_widgets[0] || native > 9999u || !p199_bpm_read(native, &centi) || centi > 99999u)
        goto restore;
    Word fractional = format == 3u ? 0x0e735240u : 0x0e7351e8u;
    Word integers = format == 3u ? 0x0e735214u : 0x0e7351bcu;
    Word native_fraction = W(p200_bpm_widgets[0] + 68u);
    const Rect *bounds = (const Rect *)(p200_bpm_widgets[0] + 24u);
    if (native_fraction != W(fractional + (native % 10u) * 4u) ||
        bounds->right - bounds->left != 16 || bounds->bottom - bounds->top != 20)
        goto restore;

    Word real_whole = centi / 100u, native_whole = native / 10u;
    int integer_changed = real_whole != native_whole;
    if (integer_changed) {
        for (Word slot = 1; slot <= 3; ++slot) {
            if (!p200_bpm_widgets[slot])
                goto restore;
            Word actual = W(p200_bpm_widgets[slot] + 68u);
            if ((slot == 1 || native_whole) && actual != W(integers + (native_whole % 10u) * 4u))
                goto restore;
            state.original[slot] = actual;
            state.image[slot] = slot == 1 || real_whole ? W(integers + (real_whole % 10u) * 4u) : OMIT;
            native_whole /= 10u;
            real_whole /= 10u;
        }
    }

    Word first = W(fractional + (centi / 10u % 10u) * 4u);
    Word second = W(fractional + (centi % 10u) * 4u);
    if (state.first != first || state.second != second || state.original[0] != native_fraction) {
        if (!prepare_sprite(first, second, native_fraction, W(fractional)))
            goto restore;
        state.first = first;
        state.second = second;
        state.original[0] = native_fraction;
    }
    if (!was_valid || state.centi != centi)
        W(window + 88u) = 1;
    state.centi = centi;
    state.valid = integer_changed ? 2u : 1u;
    return;

restore:
    if (was_valid)
        W(window + 88u) = 1;
}

static void anchor_touch(Word widget)
{
    int x = (int32_t)W(0x0e7337ecu), y = (int32_t)W(0x0e7337f0u);
    if (x < -800 || x > 800 || y < -480 || y > 480)
        return;
    x += S(0x0b306564u);
    y += S(0x0b306566u);
    const Rect *fraction = (const Rect *)(widget + 24u);
    int left = fraction->left, right = fraction->right;
    int top = fraction->top, bottom = fraction->bottom;
    Word parent = W(widget + 8u);
    for (Word slot = 1; slot <= 3; ++slot) {
        Word digit = p200_bpm_widgets[slot];
        if (!digit || W(digit + 8u) != parent)
            continue;
        const Rect *rect = (const Rect *)(digit + 24u);
        if (right - rect->left > 128 || rect->left < 0 ||
            rect->top > bottom || rect->bottom < top || rect->bottom - rect->top > 40)
            continue;
        if (rect->left < left) left = rect->left;
        if (rect->top < top) top = rect->top;
        if (rect->bottom > bottom) bottom = rect->bottom;
    }
    /* Restrict to the lower-right playback readout after translation.
     * Native layout bounds, not a guessed absolute row, set the hit area. */
    if (right + x > 640 && top + y >= 300 && bottom > top && right > left)
        p201_bpm_touch_layout(state.root, left + x, top + y, right - left, bottom - top);
}

void p200_bpm_draw(Word context, Word widget, Word slot)
{
    void (*native_draw)(Word, Word) = F(0x08d255d2u, void (*)(Word, Word));
    if (W(ROOT) != state.root || W(FORMAT) != state.format) {
        native_draw(context, widget);
        return;
    }
    if (!slot) {
        anchor_touch(widget);
        const Rect *r = (const Rect *)(widget + 24u);
        if (state.valid && W(widget + 68u) == state.original[0] &&
            r->right - r->left == 16 && r->bottom - r->top == 20) {
            p202_bpm_sprite_owner = widget;
            native_draw(context, widget);
            p202_bpm_sprite_owner = 0;
            return;
        }
    } else if (state.valid == 2u && state.original[slot] == W(widget + 68u)) {
        if (state.image[slot] == OMIT)
            return;
        if (state.image[slot] != state.original[slot]) {
            Word copy[20];
            for (Word i = 0; i < 20; ++i)
                copy[i] = W(widget + i * 4u);
            copy[17] = state.image[slot];
            native_draw(context, (Word)copy);
            return;
        }
    }
    native_draw(context, widget);
}
