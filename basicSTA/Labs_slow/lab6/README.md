# Lab 6 – Constraint debugging (dtmf_recvr_core)

**Goal:** see how constraints, not the netlist, decide what is timed, and compare a broken and a corrected SDC.

| Script | SDC |
|---|---|
| `run.tcl` | `design_slow/dtmf_recvr_core/dtmf_recvr_core.sdc` (as delivered) |
| `run_fix.tcl` | `./fix.sdc` – clocks on the `TEST_CONTROL_INST/m_*` hierarchical pins at 40/85 ns, refclk false paths, `test_mode` case value |

```
cd Labs_slow/lab6
tempus -stylus -files run.tcl     -log lab6_base.log
tempus -stylus -files run_fix.tcl -log lab6_fix.log
```

## Tasks
1. Diff `reports_base/check_timing.rpt` and `reports_fix/check_timing.rpt`. Which warnings disappear?
2. Compare `clocks.rpt`: number of clocks, periods, and where they are defined.
3. Compare `coverage.rpt`: how many timing checks are untested in each run, and why?
4. Compare `case_analysis.rpt`: what does `set_case_analysis 1 test_mode` turn off?
5. Write your own SDC fix for one remaining `check_timing` warning and re-run.

`fix.sdc` only uses hierarchical pin and port names, so it is the same file as in the FreePDK45 lab.
