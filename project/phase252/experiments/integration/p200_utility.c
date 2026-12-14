/* ARM 2.00 TEST menu. The two new switches live in RAM for this build.
 * Existing rows still use the exact ARM 1.99 callbacks and journal.
 */
typedef unsigned int Word;
typedef unsigned short Utf16;

enum { LABEL, CHOICES, CHOICE_COUNT, CURRENT, PENDING, ENABLED,
       INIT, FORMAT, BEGIN, MOVE, COMMIT, AVAILABLE, CANCEL };

typedef struct { Word fields[13]; } UtilityRow;
typedef Word (*RowCallback)(UtilityRow *);
typedef Word (*FormatCallback)(UtilityRow *, Word *);

#ifndef P200_BPM_ROW
#define P200_BPM_ROW 1
#endif

#ifndef P200_NATIVE
#define P200_NATIVE(address, type) ((type)(address))
#endif

#define ORIGINAL_ROWS ((UtilityRow *)0x091c27bcu)
#define NATIVE_BEGIN 0x08dd198cu
#define NATIVE_MOVE 0x08dd1ad0u
#define NATIVE_AVAILABLE 0x08dd20a0u
#define NATIVE_CANCEL 0x08dd20e2u

enum { PITCH_ROW = 20, BPM_ROW = 21, VISIBLE_ROWS = PITCH_ROW + 1 + P200_BPM_ROW };

static const Utf16 pitch_label[] = u"PITCH MODE";
static const Utf16 normal_label[] = u"NORMAL";
static const Utf16 precision_label[] = u"PRECISION";
static const Utf16 *const pitch_choices[] = { normal_label, precision_label };
#if P200_BPM_ROW
static const Utf16 bpm_label[] = u"BPM DECIMALS";
static const Utf16 off_label[] = u"OFF";
static const Utf16 on_label[] = u"ON";
static const Utf16 *const bpm_choices[] = { off_label, on_label };
#endif
static const Utf16 version_title[] = u"ARM PERFORMANCE";
#if P200_BPM_ROW
static const Utf16 version_value[] = u"MAIN 2.04 TEST";
#else
static const Utf16 version_value[] = u"MAIN 2.00 TEST";
#endif

static volatile Word precision_enabled __attribute__((section(".data.p200_pitch"))) = 0;
#if P200_BPM_ROW
static volatile Word bpm_enabled __attribute__((section(".data.p200_bpm"))) = 0;

void p201_bpm_toggle_precision(void)
{
    Word enabled = !(precision_enabled && bpm_enabled);
    precision_enabled = enabled;
    bpm_enabled = enabled;
}
#endif

Word p199_precision_enabled(void) { return precision_enabled; }
Word p199_bpm_decimals_enabled(void)
{
#if P200_BPM_ROW
    return bpm_enabled;
#else
    return 0;
#endif
}

static Word legacy_init(UtilityRow *row);
static Word legacy_format(UtilityRow *row, Word *buffers);
static Word legacy_begin(UtilityRow *row);
static Word legacy_commit(UtilityRow *row);
static Word extra_init(UtilityRow *row);
static Word extra_format(UtilityRow *row, Word *buffers);
static Word extra_begin(UtilityRow *row);
static Word extra_commit(UtilityRow *row);
static Word version_format(UtilityRow *row, Word *buffers);
static Word sentinel(UtilityRow *row);

#define LEGACY_ROW(label, choices, count, current) \
    {{label, choices, count, current, 0xffffffffu, 1, (Word)legacy_init, \
      (Word)legacy_format, (Word)legacy_begin, NATIVE_MOVE, (Word)legacy_commit, \
      NATIVE_AVAILABLE, NATIVE_CANCEL}}
#define EXTRA_ROW(label, choices) \
    {{(Word)label, (Word)choices, 2, 0, 0xffffffffu, 1, (Word)extra_init, \
      (Word)extra_format, (Word)extra_begin, NATIVE_MOVE, (Word)extra_commit, \
      NATIVE_AVAILABLE, NATIVE_CANCEL}}

/* Keep every inherited row index and the native 52-byte stride. Some native
 * bounds checks admit index==count, so an invisible callable guard follows
 * the visible rows. The native initialisation loop excludes that guard. */
UtilityRow p200_utility_table[VISIBLE_ROWS + 1] = {
    LEGACY_ROW(0x080f8cb0u, 0x080f8bfcu, 2, 1),
    LEGACY_ROW(0x080f8c90u, 0x080f8bf0u, 3, 1),
    LEGACY_ROW(0x080f8c6cu, 0x080f8becu, 1, 0),
    LEGACY_ROW(0x091c03f8u, 0x091c03d8u, 3, 0),
    {{0xa80d486cu,0x0e734e8cu,2,0xffffffffu,0xffffffffu,1,0x08dd0c6au,0x08dd0c6eu,0x08dd198cu,0x08dd1ad0u,0x08dd1b20u,0x08dd20a4u,0x08dd20e2u}},
    {{0xa80d48a0u,0x0e734e94u,2,0xffffffffu,0xffffffffu,1,0x08dd0c6au,0x08dd0d1eu,0x08dd198cu,0x08dd1ad0u,0x08dd1b48u,0x08dd20a0u,0x08dd20e2u}},
    {{0xa80d48b4u,0x0e734e9cu,9,0xffffffffu,0xffffffffu,1,0x08dd0c6au,0x08dd0dceu,0x08dd198cu,0x08dd1ad0u,0x08dd1b70u,0x08dd20c6u,0x08dd20e2u}},
    {{0xa80d48d2u,0x0e734ec0u,2,0xffffffffu,0xffffffffu,1,0x08dd0c6au,0x08dd0ee4u,0x08dd198cu,0x08dd1ad0u,0x08dd1bf4u,0x08dd20a0u,0x08dd20e2u}},
    {{0xa80d48eeu,0x0e734ec8u,2,0xffffffffu,0xffffffffu,1,0x08dd0c6au,0x08dd0f94u,0x08dd198cu,0x08dd1ad0u,0x08dd1c1cu,0x08dd20a0u,0x08dd20e2u}},
    {{0xa80d4974u,0x0e734ef0u,18,0xffffffffu,0xffffffffu,1,0x08dd0c6au,0x08dd1044u,0x08dd198cu,0x08dd1ad0u,0x08dd1c88u,0x08dd20a0u,0x08dd20eau}},
    {{0xa80d49a6u,0,0,0xffffffffu,0xffffffffu,1,0x08dd0c6au,0x08dd1124u,0x08dd199eu,0x08dd1aeeu,0x08dd1cb2u,0x08dd20a0u,0x08dd215cu}},
    {{0xa80d49c0u,0x0e734f40u,5,0xffffffffu,0xffffffffu,1,0x08dd0c6au,0x08dd1276u,0x08dd198cu,0x08dd1ad0u,0x08dd1d0eu,0x08dd20d8u,0x08dd20e2u}},
    {{0xa80d49d6u,0x0e734f54u,6,0xffffffffu,0xffffffffu,0,0x08dd0c6au,0x08dd1326u,0x08dd1accu,0x08dd1b1cu,0x08dd209cu,0x08dd20deu,0x08dd21c2u}},
    {{0xa80d49eeu,0x0e734f6cu,16,0xffffffffu,0xffffffffu,1,0x08dd0c6au,0x08dd1414u,0x08dd198cu,0x08dd1ad0u,0x08dd1e90u,0x08dd20a0u,0x08dd20e2u}},
    {{0xa80d4a20u,0x0e734fb4u,2,0xffffffffu,0xffffffffu,1,0x08dd0c6au,0x08dd14c6u,0x08dd198cu,0x08dd1ad0u,0x08dd1ef2u,0x08dd20a0u,0x08dd20e2u}},
    {{0xa80d4a42u,0x0e734fbcu,5,0xffffffffu,0xffffffffu,1,0x08dd0c6au,0x08dd1576u,0x08dd198cu,0x08dd1af2u,0x08dd1f6eu,0x08dd20a0u,0x08dd21a4u}},
    {{0xa80d4a60u,0,0,0xffffffffu,0xffffffffu,1,0x08dd0c6au,0x08dd1634u,0x08dd1aa8u,0x08dd1b1cu,0x08dd1f98u,0x08dd20deu,0x08dd2172u}},
    {{0xa80d4a94u,0x0e734fd0u,2,0xffffffffu,0xffffffffu,1,0x08dd0c6au,0x08dd169eu,0x08dd198cu,0x08dd1ad0u,0x08dd1fb4u,0x08dd20a0u,0x08dd20e2u}},
    {{0xa80d4aaeu,0x0e734fd8u,5,0,0xffffffffu,1,0x08dd0c64u,0x08dd1774u,0x08dd198cu,0x08dd1ad0u,0x08dd1fdcu,0x08dd20a0u,0x08dd20e2u}},
    {{0x080f8334u,0,0,0xffffffffu,0xffffffffu,0,0x08dd0c6au,(Word)version_format,0x08dd1accu,0x08dd1b1cu,0x08dd209cu,0x08dd20deu,0x08dd21c2u}},
    EXTRA_ROW(pitch_label, pitch_choices),
#if P200_BPM_ROW
    EXTRA_ROW(bpm_label, bpm_choices),
#endif
    {{0,0,0,0xffffffffu,0xffffffffu,0,(Word)sentinel,(Word)sentinel,
      (Word)sentinel,(Word)sentinel,(Word)sentinel,(Word)sentinel,(Word)sentinel}}
};
const Word p200_utility_count = VISIBLE_ROWS;

static UtilityRow *original_row(UtilityRow *row)
{
    for (Word index = 0; index < 4; ++index)
        if (row == &p200_utility_table[index])
            return &ORIGINAL_ROWS[index];
    return 0;
}

static Word legacy_init(UtilityRow *row)
{
    UtilityRow *original = original_row(row);
    if (!original) return 0;
    Word result = P200_NATIVE(original->fields[INIT], RowCallback)(original);
    row->fields[CURRENT] = original->fields[CURRENT];
    return result;
}

static Word legacy_format(UtilityRow *row, Word *buffers)
{
    UtilityRow *original = original_row(row);
    if (!original) return 0;
    Word pending = original->fields[PENDING];
    original->fields[PENDING] = row->fields[PENDING];
    Word result = P200_NATIVE(original->fields[FORMAT], FormatCallback)(original, buffers);
    original->fields[PENDING] = pending;
    return result;
}

static Word legacy_begin(UtilityRow *row)
{
    if (!original_row(row)) return 0;
    legacy_init(row);
    return P200_NATIVE(NATIVE_BEGIN, RowCallback)(row);
}

static Word legacy_commit(UtilityRow *row)
{
    UtilityRow *original = original_row(row);
    if (!original || row->fields[PENDING] >= row->fields[CHOICE_COUNT]) return 0;
    Word pending = original->fields[PENDING];
    original->fields[PENDING] = row->fields[PENDING];
    Word result = P200_NATIVE(original->fields[COMMIT], RowCallback)(original);
    original->fields[PENDING] = pending;
    for (Word index = 0; index < 4; ++index)
        p200_utility_table[index].fields[CURRENT] = ORIGINAL_ROWS[index].fields[CURRENT];
    return result;
}

static volatile Word *extra_selection(UtilityRow *row)
{
    if (row == &p200_utility_table[PITCH_ROW]) return &precision_enabled;
#if P200_BPM_ROW
    if (row == &p200_utility_table[BPM_ROW]) return &bpm_enabled;
#endif
    return 0;
}

static Word extra_init(UtilityRow *row)
{
    volatile Word *selection = extra_selection(row);
    if (selection) row->fields[CURRENT] = *selection;
    return 0;
}

static void native_string(Word buffer, const Utf16 *text)
{
    P200_NATIVE(0x080f8994u, Word (*)(Word, const Utf16 *))(buffer, text);
}

static Word extra_format(UtilityRow *row, Word *buffers)
{
    volatile Word *selection = extra_selection(row);
    if (!selection) return 0;
    Word choice = row->fields[PENDING];
    if (choice >= 2) choice = *selection;
    const Utf16 *const *values = (const Utf16 *const *)row->fields[CHOICES];
    native_string(buffers[0], (const Utf16 *)row->fields[LABEL]);
    native_string(buffers[1], values[choice]);
    return 0;
}

static Word extra_begin(UtilityRow *row)
{
    if (!extra_selection(row)) return 0;
    extra_init(row);
    return P200_NATIVE(NATIVE_BEGIN, RowCallback)(row);
}

static Word extra_commit(UtilityRow *row)
{
    volatile Word *selection = extra_selection(row);
    Word choice = row->fields[PENDING];
    if (selection && choice < 2) {
        *selection = choice;
        row->fields[CURRENT] = choice;
    }
    return 0; /* Native confirm calls its flash serializer only on return 1. */
}

static Word version_format(UtilityRow *row, Word *buffers)
{
    (void)row;
    native_string(buffers[0], version_title);
    native_string(buffers[1], version_value);
    return 0;
}

static Word sentinel(UtilityRow *row)
{
    (void)row;
    return 0;
}
