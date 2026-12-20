# Lab 13 – Signoff-style MMMC: OCV, CPPR, AOCV, SI, DRV and multi-Vt (dtmf_recvr_core)

**Goal:** turn on the full set of signoff features and add a DRV view. All three Vt libraries are loaded, so ECOs can use HVT/LVT cells.

```
cd Labs_slow/lab13
tempus -stylus -files run_MMMC.tcl -log lab13.log
```

Compared with Lab 12:
- Both library sets also contain `slow_HVT.lib` and `slow_LVT.lib` (cells named `<cell>_HVT` / `<cell>_LVT`).
- There is an `RCMAXDRV` corner with R and C scaled ×1.5, used by the `func_slow_max_DRV` view (`set_analysis_view -drv`). The RCMAX SPEF is annotated on it, so the scaling has real parasitics to work on.
- OCV, CPPR, AOCV and SI are all on. Reports go to `./reports`.

## Tasks
1. How much does CPPR give back on the worst setup path? (`report_timing -fields {... cppr_adjustment}` or the path summary.)
2. DRV view: count max-transition and max-capacitance violations (`report_constraint -drv_violation_type max_transition`, or `allviol.rpt`).
3. Pick a setup-critical cell and swap it to LVT: `eco_update_cell -insts <inst> -cells <CELL>_LVT`. Re-time. How much slack did you gain? (Lab 14 automates this.)
4. Fix one hold violation with `eco_add_repeater ... -cells DLY1X1`.

Note: only slow-corner HVT/LVT libraries exist, so the fast library set reuses them. The original FreePDK45 lab did the same thing with its LVT libraries.
