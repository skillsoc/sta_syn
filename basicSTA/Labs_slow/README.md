# basicSTA labs on GPDK045 `slow.lib`

These are the basicSTA Tempus labs ported from the FreePDK45/Nangate library to the GPDK045 `slow.lib`
(1.08 V, 125 °C). They come with HVT and LVT variants of slow.lib for multi-Vt experiments.

## Layout
```
sta_syn/
├── Makefile, README.md          make all / status sheet
└── basicSTA/
    ├── libs/slowlib/            slow.lib, slow_HVT.lib, slow_LVT.lib   (+ fast.lib when you add it)
    ├── libs/MACRO/LIBERTY/      pllclk, ram_256x16A, rom_512x16A
    ├── aocv/                    aocv_slowlib_late.aocv, aocv_slowlib_early.aocv
    ├── design_slow/             gcd, aes, ibex, dtmf_recvr_core  – netlist, SDC, SPEF on slow.lib cells
    ├── Labs_slow/lab1..14       README.md + run.tcl / run_MMMC.tcl per lab
    └── tools/slowlib_conversion/   scripts used to build the libraries and designs
```

Run every lab from its own folder: `tempus -stylus -files run.tcl -log labN.log`. MMMC labs use `run_MMMC.tcl`.

To run **all** labs in batch mode and get a status sheet, type `make all` in the repo root (see the top-level `README.md`).
It writes `Labs_slow/results/status.md`, `status.csv` and one log per run. `make` uses `scripts/batch_wrap.tcl`, which sources the lab script and exits Tempus, so the lab scripts themselves stay interactive.

## Labs
| Lab | Design | Topic |
|---|---|---|
| 1 | dtmf_recvr_core | First session: read libs/netlist/SDC, health and timing reports, GBA vs PBA |
| 3 | gcd | Small flat design, `report_timing` basics |
| 4 | aes | Medium flat design |
| 5 | ibex | Larger flat design (RISC-V core) |
| 6 | dtmf_recvr_core | Constraint debugging: as-delivered SDC vs `fix.sdc` |
| 7 | aes | Min/max libraries (setup at slow, hold at fast) |
| 8 | dtmf_recvr_core | Min/max on the full chip with macros |
| 9 | dtmf_recvr_core | Hold analysis and a manual hold ECO with slow.lib delay cells |
| 10 | dtmf_recvr_core | SPEF annotation and SI (crosstalk delay, glitch) |
| 11 | dtmf_recvr_core | MMMC basics and AOCV |
| 12 | dtmf_recvr_core | Multi-mode/multi-corner: func/scan/test × slow/fast |
| 13 | dtmf_recvr_core | Signoff MMMC: OCV, CPPR, AOCV, SI, DRV view, multi-Vt libraries loaded |
| 14 | aes | **New:** HVT/SVT/LVT timing vs leakage, mixed-Vt ECO |

(There was no lab2 in the original set; lab0 was a saved Tempus database and is not ported.)

## What changed versus the FreePDK45 labs
**Netlists.** Every Nangate cell was replaced by the slow.lib cell with the same logic function. The match was done by comparing truth tables, choosing the closest drive strength, and remapping pins.
Instance and net names are unchanged, so SPEF and SDC still line up.
Fill and tap cells (no logic, not in slow.lib) were removed. The full cell map is in `tools/slowlib_conversion/README.md`.

| Design | Std cells | Removed fill/tap |
|---|---|---|
| gcd | 608 | 307 |
| aes | 16,174 | 14,416 |
| ibex | 16,656 | 16,259 |
| dtmf_recvr_core | 8,230 (+4 macros) | 0 |

**SPEF.** Only the `inst:PIN` names and the `*D` driver-cell names were remapped. All R and C values are untouched.

**SDC.**
| Design | Change |
|---|---|
| gcd | clock 0.46 → **1.85 ns**; I/O delays kept at 20 % of the period |
| aes | clock 0.82 → **3.6 ns**; I/O delays kept at 20 % |
| ibex | clock 2.2 → **11.5 ns**; I/O delays kept at 20 % |
| dtmf_recvr_core | leaf-pin names remapped (e.g. `p214748365A98/ZN` → `/Y`); `set_dont_use` lib cells mapped (`LOGIC0_X1` → `TIELO`), fill/antenna lines commented out; **hold uncertainty 0.6 → 0.25 ns**. Clock periods unchanged. |

The three flat designs were synthesised for a much faster Nangate45 corner: slow.lib paths are about 4.2× longer.
New periods were picked from an offline estimate so each design sits close to zero slack.
The dtmf hold uncertainty was reduced because slow.lib clock-to-Q (~0.33 ns) is about 4× faster than the old library's.
At 0.6 ns, about 1,150 of 1,477 endpoints would fail hold. At 0.25 ns the estimate is about 150.

**AOCV.** Same tables as before; `object_spec` now targets `slow*/*` and `fast*/*`.

## fast.lib
Only slow.lib was supplied. Labs 7–13 load `libs/slowlib/fast.lib` for the hold/early side when the file exists.
Until then they fall back to slow.lib and print an `INFO:` line. Drop in the GPDK045 `fast.lib` to get real min/max behaviour.

## Status
- Checked here:
  - Every converted netlist instance has the same connectivity as the original under the pin map, and every cell and pin exists in slow.lib.
  - Every SPEF `inst:pin` reference resolves to a real pin.
  - Every SDC leaf pin exists.
  - The HVT/LVT tables are scaled 5–7 % in the intended direction, and the hold tables are unchanged.
  - All lab scripts were dry-run in Tcl: syntax is correct and every file they reference exists.
- **Not yet checked:** none of this has been run in Tempus here. Slack numbers in the READMEs come from a simplified Python STA (ideal clocks, lumped wire caps, no false paths or case analysis), so treat them as trends.
