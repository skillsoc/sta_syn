# Lab 11 – MMMC basics and AOCV (dtmf_recvr_core)

**Goal:** move from `read_lib`/`read_sdc` to an MMMC setup (library set → timing condition → delay corner → analysis view), and apply AOCV derates.

```
cd Labs_slow/lab11
tempus -stylus -files run_MMMC.tcl -log lab11.log
```

| MMMC object | Value |
|---|---|
| library set | `libset_slow` = slow.lib + macros, AOCV `aocv/aocv_slowlib_late.aocv` |
| rc corner | `RCMAX` ← `corner_worst_RCMAX.spef.gz` |
| constraint mode | `functional_mode` ← `SDC/dtmf_recvr_core.pr.sdc` (4 ns clocks) |
| view | `func_slow_max` (setup and hold) |

The AOCV tables are the course's original tables. Only `object_spec` was changed from `FreePDK45_lib*/*` to `slow*/*` and `fast*/*`, so they also cover the `_HVT`/`_LVT` libraries.

## Tasks
1. Compare `timing_noAOCV.rpt` and `timing_AOCV.rpt`. What is the derate on a 3-stage path versus a 20-stage path?
2. Why does AOCV penalise short paths more than long ones?
3. The functional-mode SDC uses 4 ns clocks. With slow.lib the critical path is roughly 10 ns. Find it, then work out the maximum frequency.
