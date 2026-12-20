# Lab 5 – ibex on slow.lib

**Goal:** time a flat, OpenROAD-generated netlist with a single library and get comfortable with `report_timing`.

| Item | File |
|---|---|
| Library | `libs/slowlib/slow.lib` |
| Netlist | `design_slow/ibex/ibex.v` (16,656 std cells; fill/tap cells removed) |
| SDC | `design_slow/ibex/ibex.sdc` – clock period **11.5 ns** (was 2.2 ns for Nangate45) |
| SPEF (optional) | `design_slow/ibex/SPEF/corner_worst_RCMAX.spef.gz` |

```
cd Labs_slow/lab5
tempus -stylus -files run.tcl -log lab5.log
```

## Tasks
1. How many instances, registers and clocks does the design have?
2. Report the worst setup path. Which cell types dominate the delay? What is the clock-to-Q of the launching flop?
3. Use `report_timing -max_paths 10 -nworst 2` and `-from/-to/-through` to explore other paths.
4. `report_timing -early`: how much hold margin is there?
5. Add `read_spef ../../design_slow/ibex/SPEF/corner_worst_RCMAX.spef.gz` before `update_timing`. How much does the worst slack move once real wire RC is annotated?

## What to expect
The period was re-chosen for slow.lib so the design sits right at the edge of timing.
An offline estimate (ideal clocks, no wire delay) gave **about 13 endpoints, WNS ≈ −0.06 ns** for setup and no hold violations.
Tempus adds propagated-clock skew and wire RC, so expect somewhat worse numbers.
