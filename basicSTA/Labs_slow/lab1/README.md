# Lab 1 – First Tempus session (dtmf_recvr_core, slow.lib)

**Goal:** load a full design (standard cells + PLL/RAM/ROM macros), apply constraints, run timing and produce the standard set of health and timing reports.

| Item | File |
|---|---|
| Std-cell library | `libs/slowlib/slow.lib` (GPDK045, 1.08 V, 125 °C) |
| Macros | `libs/MACRO/LIBERTY/{pllclk,ram_256x16A,rom_512x16A}.lib` |
| Netlist | `design_slow/dtmf_recvr_core/dtmf_recvr_core.v.gz` (8,230 std cells + 4 macros) |
| SDC | `design_slow/dtmf_recvr_core/dtmf_recvr_core.sdc` (40 ns clocks on `TEST_CONTROL_INST/m_*` pins) |

```
cd Labs_slow/lab1
tempus -stylus -files run.tcl -log lab1.log
```

## Tasks
1. Read `reports/check_design.rpt` and `reports/check_timing.rpt`. Are there unconstrained endpoints or unclocked registers? Which ports have no input/output delay?
2. `reports/clocks.rpt`: list the clocks, their source pins and periods.
3. `reports/analysis_summary.rpt`: what are WNS/TNS for setup and hold?
4. Take the first path in `worst_max_path.rpt` and identify the launch clock, capture clock, the startpoint/endpoint cells (note the slow.lib names: `SDFFRX1`, `NAND2X1`, `INVX2`…), and where the delay is spent.
5. Compare `worst_max_path.rpt` (GBA) with `pba_50_paths.rpt` (PBA). How much pessimism does PBA remove on the worst path?

## Notes
- No SPEF is loaded here, so `annotated.rpt` shows every net as un-annotated (parasitics arrive in Lab 10).
- `set_wire_load_mode` in the SDC is ignored: slow.lib has no wire-load models.
