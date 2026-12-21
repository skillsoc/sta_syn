# Low-Power Synthesis Labs – Cadence Genus (UPF 1.0)

This folder (`lowpower_synth/` in the `skillsoc/sta_syn` repository) contains five hands-on low-power labs for Cadence Genus, packed in one archive:

| Lab | Topic |
|---|---|
| 1 | Clock gating (ICG) and its effect on power |
| 2 | How clock frequency affects power |
| 3 | Level shifters between two voltage domains |
| 4 | Isolation cells for a domain that can power off |
| 5 | Enable level shifters (level shifting and isolation in one cell) |

This README takes you from the archive to a full run of all five labs with one `make` command.

---

## What you need

| Requirement | How to check |
|---|---|
| A Linux machine or server with Cadence Genus installed | Ask your lab administrator |
| A valid Genus license | `genus` must start without license errors |
| `make`, `tar`, `bash` | `which make tar bash` should print three paths |

---

## Step 1: Get the archive

**Option A: clone the repository**
```bash
git clone https://github.com/skillsoc/sta_syn.git
cd sta_syn/lowpower_synth
```

**Option B: download only the archive.** Copy `lp_low_power_labs.tar.gz` into a working folder, for example:
```bash
mkdir -p ~/lp_work
cp lp_low_power_labs.tar.gz ~/lp_work/
cd ~/lp_work
```

Check that the archive is there:
```bash
ls -lh lp_low_power_labs.tar.gz
```

---

## Step 2: Unpack (untar) the archive

```bash
tar -xzvf lp_low_power_labs.tar.gz
```
The flags mean: `-x` extract, `-z` it is gzip-compressed, `-v` list files as they are extracted, `-f` the archive file name follows.

This creates a folder called `lp_labs`. Go into it:
```bash
cd lp_labs
ls
```
You should see:
```
Makefile  README.md  common  lab1_icg  lab2_clock_freq  lab3_level_shifter
lab4_isolation  lab5_enable_level_shifter  scripts
```

**Folder layout:**
```
lp_labs/
├── Makefile                  <- runs all labs and checks the results
├── README.md                 <- overview of the five labs
├── common/
│   ├── lib/                  <- Liberty libraries (slow_pg, slow_pg_0p9, power_management)
│   ├── rtl/lp_top.v          <- the design used by every lab
│   ├── sdc/lp_top.sdc        <- clock and I/O constraints
│   └── scripts/              <- shared report script
├── scripts/check_run.sh      <- checks each Genus log for errors
└── labN_*/                   <- one folder per lab: README, schematic, run script, UPF
```

---

## Step 3: Set up the Genus environment

Load the Cadence tools the way your lab or university does it. Usually this is one of:
```bash
source /path/to/cadence/setup.bash      # bash
source /path/to/cadence/cshrc           # csh / tcsh
module load genus                       # if your site uses environment modules
```
Then confirm that Genus is found:
```bash
which genus
```
This must print a path, such as `/tools/cadence/GENUS211/bin/genus`.
If it prints nothing, Genus is not set up yet. Fix that before you continue.

Make sure the checker script can run:
```bash
chmod +x scripts/check_run.sh
```

---

## Step 4: Read about the labs (recommended)

Each lab folder has its own `README.md` with a colour schematic of the design. Green is the always-on domain (PD_TOP) and red is the core domain (PD_CORE).
Open them in a Markdown viewer, VS Code, or the repository web page. You can also view the schematic directly:
```bash
cat lab3_level_shifter/README.md
eog lab3_level_shifter/lab3_schematic.png     # or: display / xdg-open / firefox
```

---

## Step 5: Try one lab first (recommended)

Run one small lab first, so any setup problem shows up quickly:
```bash
make lab1
```
This runs Genus twice (without and with clock gating) and prints a status table like this:
```
LAB    RUN      STATUS   ERRORS WARNS  LOW-POWER CELLS          POWER (last Total line)
lab1   noicg    PASS     0      12     ICG_TOTAL=0 ...          ...
lab1   icg      PASS     0      12     TLATNCA*=2 ICG_TOTAL=2   ...
```
The other labs show `NOT RUN` because they haven't been run yet. That is expected.

---

## Step 6: Run all the labs

```bash
make
```
(`make` and `make all` do the same thing.)

This runs all 8 Genus sessions in order, one after another:

| # | Run | Lab folder |
|---|---|---|
| 1 | Lab 1 without ICG | `lab1_icg` |
| 2 | Lab 1 with ICG | `lab1_icg` |
| 3 | Lab 2 at 10 ns | `lab2_clock_freq` |
| 4 | Lab 2 at 5 ns | `lab2_clock_freq` |
| 5 | Lab 2 at 2.5 ns | `lab2_clock_freq` |
| 6 | Lab 3 level shifters | `lab3_level_shifter` |
| 7 | Lab 4 isolation | `lab4_isolation` |
| 8 | Lab 5 enable level shifters | `lab5_enable_level_shifter` |

If one run fails, the others still run. At the end you get the status table for all 8 runs.

To keep a copy of everything printed to the screen:
```bash
make 2>&1 | tee make_run.log
```

---

## Step 7: Read the results

| File | What it contains |
|---|---|
| `status_report.txt` | One line per run: PASS / FAIL, number of errors and warnings, low-power cells inserted, total power |
| `errors_summary.txt` | Every error, with its log line number and the lines around it |
| `labN_*/reports/` | The Genus reports for that lab: area, gates, timing, power, low-power cell counts |
| `labN_*/<run>.log` | The full Genus log for each run |
| `labN_*/lp_top_<run>.v` | The synthesized (mapped) netlist |

A run is marked **PASS** only if all of these hold:
- Genus finished without errors.
- All the reports were written.
- The expected low-power cells were inserted:

| Lab | Cells expected |
|---|---|
| Lab 1 (ICG run) | ICG cells |
| Lab 3 | LSLH and LSHL level shifters |
| Lab 4 | ISOLO isolation cells |
| Lab 5 | LSLHEN and LSHL cells |

Now go through each lab's `README.md` and answer its questions using the reports.

---

## Useful make commands

| Command | What it does |
|---|---|
| `make` | Runs all labs, then shows the status |
| `make lab3` | Runs only one lab (`lab1` … `lab5`) |
| `make status` | Shows the status again without re-running Genus |
| `make errors` | Prints all errors collected |
| `make clean` | Deletes all logs, reports and netlists so you can start fresh |
| `make help` | Shows this list |
| `make GENUS=/full/path/to/genus` | Uses a specific Genus binary |

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `genus: command not found` or `NOT RUN` for every lab | Genus isn't on your PATH. Redo Step 3, or run `make GENUS=/full/path/to/genus` |
| License error in the log | Check your license setup (for example `CDS_LIC_FILE` or `LM_LICENSE_FILE`) with your administrator |
| `Permission denied: ./scripts/check_run.sh` | `chmod +x scripts/check_run.sh` |
| `make: command not found` | Install `make`, or ask your administrator |
| A lab shows `FAIL` | Open `errors_summary.txt`. It shows the failing command and the Genus message ID (for example `[CPI-506]`). Check the full log in that lab folder |
| `EXPECTED CELLS NOT INSERTED` | Genus ran but did not insert the low-power cells. Check the UPF mapping lines in that lab and the `verify_power_structure` reports |
| A command or attribute is not recognized | Command names differ slightly between Genus versions. Run `help <command>` inside Genus. Your instructor can adjust the script |
| Want to run sessions in parallel | `make -j4` (needs 4 Genus licenses at the same time) |

When you ask for help, send `status_report.txt` and `errors_summary.txt`. They contain everything needed to find the problem.

---

## Quick reference (all steps)

```bash
git clone https://github.com/skillsoc/sta_syn.git
cd sta_syn/lowpower_synth
tar -xzvf lp_low_power_labs.tar.gz
cd lp_labs
source /path/to/cadence/setup.bash      # your site's Genus setup
which genus                             # must print a path
chmod +x scripts/check_run.sh
make lab1                               # quick test
make                                    # run all labs
cat status_report.txt
cat errors_summary.txt                  # only if something failed
```

> **Note:** `slow_pg_0p9.lib` and `power_management.lib` are teaching libraries. Their timing is scaled from a real library, not measured on silicon.
> The power and timing numbers are good for comparing labs with each other, not for real chip sign-off.
