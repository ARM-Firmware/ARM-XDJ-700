#ifndef XDJ700_PHASE_BUFFERED_DRAW_H
#define XDJ700_PHASE_BUFFERED_DRAW_H
#include <stdint.h>
/* UI owner only. Uses the existing phase surfaces; no heap, transport or timer.
 * Returns zero for the preserved vector renderer to handle a rejected map. */
int bn_phase_draw_buffered(uint32_t handle,uint32_t bar,uint32_t elapsed,uint32_t row);
#endif
