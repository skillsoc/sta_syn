# Lab 10 – Parasitics and signal integrity (dtmf_recvr_core)

**Goal:** annotate SPEF, check annotation, then switch on SI (crosstalk delay and glitch) and see the effect.

```
cd Labs_slow/lab10
tempus -stylus -files run.tcl -log lab10.log
```

The SPEF (`corner_worst_CMAX.spef.gz`) is the original Encounter extraction. Pin names and `*D` cell names were remapped to slow.lib (`*1234:ZN` → `*1234:Y`, `*D NAND2_X1` → `*D NAND2X1`). R and C values are unchanged.

## Tasks
1. `report_annotated_parasitics`: are all nets annotated? If not, which ones are missing and why?
2. Compare `timing_noSI.rpt` and `timing_SI.rpt`. Which stages pick up delta delay?
3. `noise.rpt`: list the worst glitch victims. Are any above the noise threshold?
4. Try the other SPEF corners (`RCMAX`, `RCMIN`, `CMIN`, `RMAX`, `RMIN`). Which corner is worst for setup, and which for hold?
