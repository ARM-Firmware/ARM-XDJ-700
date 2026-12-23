# ARM XDJ-700 · MAIN 3.12 TEST

The beatgrid conversion loop now takes 12 instructions per beat, down from 17. Across eight simulated loads we measured 25.57% fewer instructions than on 3.11. Long-track protection and the updated Beat Jump queue remain in place.

## Changes since 3.10

This release includes the 3.11 fixes for low memory and reused beatgrid data. With sufficient memory, the player can convert up to 65,535 beats. A free reserve can hold up to 4,095 beats. If there is no space for a new grid it may be unavailable.

Beat Jump queues up to 12 requests and processes at most 8 per cycle. The player drops requests older than 125 ms. A full queue may reject an additional command.

## What we measured

The same eight simulated loads took 51,022 SH-4 instructions compared with 68,554 on 3.11 and 68,264 on 3.10. All 74 measured conversions used fewer instructions than 3.11. Some very short synthetic grids of 1–9 beats still cost more than 3.10. Frame rate, audio latency and actual load time require hardware measurements.

A physical check on two linked XDJ-700 players with one USB drive in each is pending. Test one player first. Third-party firmware may render the device unusable. The builder runs locally and checks both original inputs and the resulting XDJ700M.UPD file. Optional statistics never include the firmware.

[Software report](REPORT_TEST.md) · [Hardware checklist](COLLAUDO.md)

SHA-256 of XDJ700M.UPD

abdd4677dec3c2c5dd33c3207544d331fb64e30ca66ec3ffde915810e43ac0f6
