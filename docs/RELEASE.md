# ARM XDJ-700 · MAIN 3.09 TEST

The display targets 30 FPS. The normal GUI cycle now waits for 33 ms and updates its timers accordingly. New frames are presented at least two panel refreshes apart. Late frames wait for the next available refresh. No new FPS setting or display overclock.

The player now carries signed beatgrid adjustments through loading, cache reuse and confirmation of an edit. Both loading paths clear the correct grid field. The Type 2 Phase Meter carries time across the bar boundary when a precise LINK sample and a fresh beat are unavailable.

Software checks covered simulated loop exits at 16, 32 and 64 beats. These checks use synthetic positions. They cannot establish real audio alignment, CPU headroom or physical frame rate. With an unadjusted grid and uninterrupted LINK timing, the original misalignment may have a different cause.

The builder produces one XDJ700M.UPD for the XDJ-700. Inputs stay on your computer. Use the USB check before installation. This independent experimental build has not yet been validated on hardware. An unofficial update can render the player unusable.

SHA-256

`41def26d45840db3d3c9eead90e26a9736b55d127cbd91db3ccb752d3bc206d0`
