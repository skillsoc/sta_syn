# Lab 9 – Hold analysis and hold fixing (dtmf_recvr_core)

**Goal:** find hold violations, understand why they happen, and fix one with an ECO delay cell.

```
cd Labs_slow/lab9
tempus -stylus -files run.tcl -log lab9.log
```

## Tasks
1. `reports/hold_viol_before.rpt`: how many hold violations are there, and on which clock domains?
2. Pick the worst one. Is it a scan path (Q → SI) or a functional path? What is the data-path delay versus the hold requirement and clock skew?
3. Fix it by hand. Uncomment and edit the `eco_add_repeater` line in `run.tcl`, choosing your endpoint and a delay cell (`DLY1X1`, `DLY2X1`, `DLY3X1`, `DLY4X1`, `HOLDX1`). Re-run and compare `hold_viol_after.rpt`.
4. Check that the fix did not create a setup violation on the same endpoint.

## Note on the hold numbers
slow.lib flops have a clock-to-Q of about 0.33 ns, against about 1.5 ns for the old FreePDK45 "worst" library.
To keep the hold labs realistic, the hold clock uncertainty in the dtmf SDCs was reduced from 0.6 ns to 0.25 ns.
The change is marked `[slow.lib]` in the SDC.
