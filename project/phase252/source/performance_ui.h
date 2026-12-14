#ifndef PE_UI_H
#define PE_UI_H
/* Integer-only GUI collector and calibrated touch sampler boundaries. */
void pe_ui_tick(void);
void pe_ui_close(void);
unsigned pe_touch_filter(unsigned active,unsigned x,unsigned y,unsigned raw);
#endif
