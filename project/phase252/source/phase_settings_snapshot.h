/* Phase-only snapshot of the shared flags used by the confirmed BJ1 payload.
 * Keep this reader's original three-bit mask; other modules use their own header. */
#ifndef PHASE_SETTINGS_SNAPSHOT_H
#define PHASE_SETTINGS_SNAPSHOT_H
#define CUSTOM_SETTINGS_ADDRESS 0x080f7f0cu
#define CUSTOM_SETTINGS_MAGIC 0x50313953u
#define CUSTOM_PHASE_LINES 1u
#define CUSTOM_MAIN_RGB 2u
#define CUSTOM_PREVIEW_RGB 4u
#define CUSTOM_DEFAULTS 7u
#define CUSTOM_THREEBAND 8u
#define CUSTOM_BEATJUMP 16u
#define CUSTOM_MASK 7u
static unsigned int custom_flags(void) {
#ifdef PM_HOST_TEST
    volatile unsigned int *p=pm_memory(CUSTOM_SETTINGS_ADDRESS);
#else
    volatile unsigned int *p=(volatile unsigned int *)CUSTOM_SETTINGS_ADDRESS;
#endif
    if(p[0]!=CUSTOM_SETTINGS_MAGIC)return CUSTOM_DEFAULTS;
    return p[1]&CUSTOM_MASK;
}
#endif

