# Static Timing Analysis labs on GPDK045 (Cadence Tempus)

Fourteen hands-on STA labs (setup/hold, min/max, SPEF + SI, MMMC, AOCV/OCV/CPPR, multi-Vt) on four designs – gcd, aes, ibex and dtmf_recvr_core – using the GPDK045 `slow.lib` plus HVT/LVT variants.

## Quick start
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

### Status values
| Status | Meaning |
|---|---|
| PASS | script ran to the end, no `**ERROR` in the log, all expected reports written |
| ERRORS | script ran to the end but Tempus printed `**ERROR` lines (see the note and the log) |
| FAIL | script stopped (Tcl error, crash), or expected reports are missing |
| TIMEOUT | killed after `TIMEOUT` seconds (default 3600) |
| NOT_RUN | `tempus` not found, or the lab has not been run yet |

## Doing the labs by hand
Each lab folder has a `README.md` with the tasks. Run it interactively from that folder:
```
cd basicSTA/Labs_slow/lab1
tempus -stylus -files run.tcl -log lab1.log
```
See `basicSTA/Labs_slow/README.md` for the lab list, the libraries (slow / HVT / LVT) and what changed from the FreePDK45 version.
