# Lab 8 – Min/Max analysis on the full chip (dtmf_recvr_core)

**Goal:** the same min/max flow as Lab 7, on the hierarchical design with macros. Produces the full report set from `../scripts/reports.tcl`.

```
cd Labs_slow/lab8
tempus -stylus -files run.tcl -log lab8.log
```
(fast.lib handling as in Lab 7)

## Tasks
1. From `reports/analysis_summary.rpt`, note setup and hold WNS/TNS and the violator counts per clock group.
2. Find the worst setup path that starts or ends at a macro (RAM/ROM/PLL). What are the macro's clock-to-Q and setup values?
3. `reports/inactive_arcs.rpt`: which arcs are disabled and why (case analysis, loops)?
4. Look at the clock paths with `-path_type full_clock`. What is the skew on the worst setup path?
