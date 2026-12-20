# Lab 12 – Multi-mode, multi-corner (dtmf_recvr_core)

**Goal:** analyse setup and hold across functional, scan and test modes and slow/fast corners in one run.

```
cd Labs_slow/lab12
tempus -stylus -files run_MMMC.tcl -log lab12.log
```

| View | Mode | Corner | Used for |
|---|---|---|---|
| func_slow_max | functional (`pr.sdc`) | slow.lib / RCMAX | setup |
| func_fast_min | functional | fast.lib* / RCMIN | hold |
| scan_fast_min | scan (`scan.sdc`) | fast.lib* / RCMIN | hold |
| test_fast_min | test (`test.sdc`) | fast.lib* / RCMIN | hold |

\* Taken from `libs/slowlib/fast.lib` if present, otherwise slow.lib (see Lab 7).

## Tasks
1. `reports/analysis_summary.rpt`: which view dominates setup, and which dominates hold?
2. Compare `hold_scan_fast_min.rpt` and `hold_func_fast_min.rpt`. Why does scan mode have different hold violations? Look at `set_false_path -hold -from [all_registers]` and the multicycle paths in `scan.sdc`.
3. Add a `scan_slow_max` setup view and re-run. What changes?
