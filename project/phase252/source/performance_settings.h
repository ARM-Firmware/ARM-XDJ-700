#ifndef PE_SETTINGS_H
#define PE_SETTINGS_H
unsigned bn_preference_commit(unsigned row);
void bn_pref_performance_mode(unsigned mode);
void bn_pref_observe_tap(void);
void bn_pref_native_write(unsigned,unsigned,unsigned,unsigned);
unsigned bn_pref_consume(unsigned,unsigned,unsigned,unsigned);
void bn_pref_boot_before(void);void bn_pref_boot_after(void);
void bn_pref_reset_before(void);void bn_pref_reset_after(void);
#endif
