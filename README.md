# STA and Synthesis labs on GPDK045 (Cadence Tempus + Genus)

Hands-on labs for static timing analysis and low-power synthesis, using the GPDK045 `slow.lib` library family.

| Part | Tool | Folder | Labs | Start here |
|---|---|---|---|---|
| 1. Static timing analysis | Cadence **Tempus** | `basicSTA/` | 14 labs: setup/hold, SPEF + SI, MMMC, AOCV/OCV/CPPR, multi-Vt | [Part 1 below](#part-1--static-timing-analysis-tempus) |
| 2. Low-power synthesis | Cadence **Genus**, UPF 1.0 | `lowpower_synth/` | 5 labs: clock gating, frequency vs power, level shifters, isolation, enable level shifters | [lowpower_synth/README.md](lowpower_synth/README.md) |

Both parts work the same way: unpack or clone, load your Cadence setup, run `make`, then read the status report.

```
git clone https://github.com/skillsoc/sta_syn.git
cd sta_syn
```

---

## Part 1 – Static timing analysis (Tempus)

Fourteen hands-on STA labs (setup/hold, min/max, SPEF + SI, MMMC, AOCV/OCV/CPPR, multi-Vt) on four designs – gcd, aes, ibex and dtmf_recvr_core – using the GPDK045 `slow.lib` plus HVT/LVT variants.

### Quick start
```
git clone https://github.com/skillsoc/sta_syn.git
cd sta_syn
source <your Cadence setup>      # so that "tempus" is on PATH
make check                       # tools and input files present?
make all                         # run every lab, then write the status sheet
```

`make all` runs each lab in batch mode, checks it for errors, and writes a status sheet:

- `basicSTA/Labs_slow/results/status.md` – table: run, executed yes/no, PASS / ERRORS / FAIL / TIMEOUT / NOT_RUN, error and warning counts, runtime, first error line
- `basicSTA/Labs_slow/results/status.csv` – the same, for a spreadsheet
- `basicSTA/Labs_slow/results/logs/<run>.log` – full Tempus log of every run

`make all` exits non-zero if any lab did not pass, so it can also be used in CI.

| Command | What it does |
|---|---|
| `make all` | check, run all 17 lab runs, write the status sheet |
| `make lab9` | run one lab (`make list` shows all run names, e.g. `lab6_fix`, `lab14_hvt`) |
| `make lab6` / `make lab14` | run every part of a multi-part lab |
| `make status` | rebuild the sheet from the last results |
| `make clean` | delete all reports, logs and results |
| `make all TIMEOUT=7200 TEMPUS=/tools/cadence/SSV/bin/tempus` | change the per-lab time limit or the tempus binary |
| `make all TEMPUS_OPTS="-stylus -no_gui"` | change the Tempus options (default shown) |

#### Status values
| Status | Meaning |
|---|---|
| PASS | script ran to the end, no `**ERROR` in the log, all expected reports written |
| ERRORS | script ran to the end but Tempus printed `**ERROR` lines (see the note and the log) |
| FAIL | script stopped (Tcl error, crash), or expected reports are missing |
| TIMEOUT | killed after `TIMEOUT` seconds (default 3600) |
| NOT_RUN | `tempus` not found, or the lab has not been run yet |

### Doing the labs by hand
Each lab folder has a `README.md` with the tasks. Run it interactively from that folder:
```
cd basicSTA/Labs_slow/lab1
tempus -stylus -files run.tcl -log lab1.log
```
See `basicSTA/Labs_slow/README.md` for the lab list, the libraries (slow / HVT / LVT) and what changed from the FreePDK45 version.

---

## Part 2 – Low-power synthesis (Genus, UPF 1.0)

Five labs on one shared design (`lp_top`: an 8-bit counter plus a 16-bit data register, with `u_core` as the switchable / low-voltage domain).
Every lab folder has a README with a colour schematic: green = always-on PD_TOP, red = PD_CORE.

| Lab | Topic | Low-power cells Genus inserts |
|---|---|---|
| 1 | Clock gating (ICG) vs power | TLATNCA / TLATNTSCA |
| 2 | Clock frequency vs power (10 / 5 / 2.5 ns) | none |
| 3 | Level shifters, 1.08 V ↔ 0.90 V | LSHL, LSLH |
| 4 | Isolation cells, switchable 1.08 V domain | ISOLO |
| 5 | Enable level shifters, switchable 0.90 V domain | LSHL, LSLHEN |

### Quick start
```
cd sta_syn/lowpower_synth
tar -xzvf lp_low_power_labs.tar.gz
cd lp_labs
source <your Cadence setup>      # so that "genus" is on PATH
make lab1                        # quick test
make                             # run all 8 Genus sessions, then print the status table
```

`make` writes `status_report.txt` (PASS / FAIL per run, error and warning counts, low-power cells inserted, total power) and `errors_summary.txt` (every error with log context).
A run passes only if Genus finished without errors, all reports were written, and the expected low-power cells were actually inserted.

| Command (inside `lp_labs/`) | What it does |
|---|---|
| `make` / `make all` | run all labs, then show status |
| `make lab3` | run one lab (`lab1` … `lab5`) |
| `make status` | re-check existing logs without re-running Genus |
| `make errors` | print all collected errors |
| `make clean` | delete logs, reports and netlists |
| `make GENUS=/path/to/genus` | use a specific Genus binary |

The step-by-step student guide is in [lowpower_synth/README.md](lowpower_synth/README.md).

**Libraries in the archive (`lp_labs/common/lib/`):**
- `slow_pg.lib`: GPDK045 `slow.lib` with power and ground pins added for the UPF flow, at 1.08 V.
- `slow_pg_0p9.lib`: the same cells at 0.90 V.
- `power_management.lib`: level-shifter and isolation cells.

The 0.90 V library and `power_management.lib` are teaching libraries, with timing scaled from `slow.lib` rather than characterized on silicon.
