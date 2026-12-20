# Lab 14 – Multi-Vt: HVT / SVT / LVT timing and leakage trade-off (aes)   *(new)*

**Goal:** see how threshold voltage trades speed for leakage, then build a mixed-Vt design that meets timing with as little leakage as possible.

## Libraries
| Library | Cells | Timing (delay, slew, setup, recovery, min-pulse) | Leakage + internal power |
|---|---|---|---|
| `slow.lib` (SVT) | `NAND2X1` … | reference | reference |
| `slow_HVT.lib` | `NAND2X1_HVT` … | **+5 % … +7 %** | **−5 % … −7 %** |
| `slow_LVT.lib` | `NAND2X1_LVT` … | **−5 % … −7 %** | **+5 % … +7 %** |

Each timing table and each cell's leakage got its own random factor in the 5–7 % range (seeded, so the libraries can be regenerated with `tools/slowlib_conversion/mkvt.py`).
Whole tables are scaled, so they stay monotonic.
Hold/removal tables, pin capacitances, functions and areas are unchanged, so all three flavours are drop-in swaps for each other.

## Part A – one flavour at a time
```
cd Labs_slow/lab14
VT=SVT tempus -stylus -files run.tcl -log lab14_SVT.log
VT=HVT tempus -stylus -files run.tcl -log lab14_HVT.log
VT=LVT tempus -stylus -files run.tcl -log lab14_LVT.log
python3 ../../tools/slowlib_conversion/vt_leakage.py ../../design_slow/aes/aes.v          ../../libs/slowlib/slow*.lib
python3 ../../tools/slowlib_conversion/vt_leakage.py ../../design_slow/aes/aes_HVT.v.gz   ../../libs/slowlib/slow*.lib
python3 ../../tools/slowlib_conversion/vt_leakage.py ../../design_slow/aes/aes_LVT.v.gz   ../../libs/slowlib/slow*.lib
```
Fill in:

| | WNS (ns) | TNS (ns) | # setup violators | total cell leakage (nW) |
|---|---|---|---|---|
| SVT | | | | |
| HVT | | | | |
| LVT | | | | |

Reference values from the offline estimate (ideal clocks, no wire delay; Tempus will differ):

| | critical path | setup violators | cell leakage |
|---|---|---|---|
| SVT | 3.93 ns | 11 | 2,176 nW |
| HVT | 4.18 ns (+6.5 %) | 32 | 2,047 nW (−5.9 %) |
| LVT | 3.69 ns (−6.1 %) | 1 | 2,309 nW (+6.1 %) |

## Part B – mixed Vt
```
tempus -stylus -files run_mixed_vt.tcl -log lab14_mixed.log
python3 ../../tools/slowlib_conversion/vt_leakage.py reports_mixed/aes_mixed_vt.v ../../libs/slowlib/slow*.lib
```
The script starts from the all-HVT netlist. It swaps only the cells on failing setup paths, first HVT→SVT and then SVT→LVT (`eco_update_cell`), and writes `reports_mixed/aes_mixed_vt.v`.

## Questions
1. Compare the mixed-Vt result with all-SVT and all-LVT. Which meets timing with the lowest leakage?
2. What fraction of cells had to leave HVT?
3. Hold timing barely changes between flavours. Why? (Hold tables were not scaled; only the clock-to-Q and data-path delays move.)
4. In a real library HVT leakage is often 5–10× lower, not 5–7 %. How would that change your strategy?
