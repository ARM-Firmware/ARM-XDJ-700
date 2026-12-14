#ifndef P199_SETTINGS_H
#define P199_SETTINGS_H
unsigned p199_preference_commit(unsigned row);
void p199_pref_performance_mode(unsigned mode);
void p199_pref_observe_tap(void);
void p199_pref_native_write(unsigned,unsigned,unsigned,unsigned);
unsigned p199_pref_consume(unsigned,unsigned,unsigned,unsigned);
void p199_pref_boot_before(void);void p199_pref_boot_after(void);
void p199_pref_reset_before(void);void p199_pref_reset_after(void);
unsigned p199_precision_enabled(void);
unsigned p199_bpm_decimals_enabled(void);
unsigned p199_phase_type(void);
#endif
