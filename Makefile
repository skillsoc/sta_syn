###############################################################################
# basicSTA - run every Tempus lab on GPDK045 slow.lib and produce a status sheet
#
#   git clone https://github.com/skillsoc/sta_syn.git && cd sta_syn
#   make all            # run all labs, then print/write the status sheet
#   make lab9           # run one lab           make list    # show all runs
#   make status         # rebuild the sheet     make clean   # remove all outputs
#
# Knobs:  make all TEMPUS=/path/to/tempus TEMPUS_OPTS="-stylus -no_gui" TIMEOUT=3600
# Status sheet: basicSTA/Labs_slow/results/status.md  (+ status.csv, logs/)
###############################################################################
SHELL       := /bin/bash
LAB_ROOT    := basicSTA/Labs_slow
SCRIPTS     := $(LAB_ROOT)/scripts
TEMPUS      ?= tempus
TEMPUS_OPTS ?= -stylus -no_gui
TIMEOUT     ?= 3600
export TEMPUS TEMPUS_OPTS TIMEOUT

# run name  ->  lab dir | script | env | expected outputs (relative to the lab dir)
R_lab1        := lab1  | run.tcl            |        | reports/analysis_summary.rpt reports/worst_max_path.rpt
R_lab3        := lab3  | run.tcl            |        | reports/analysis_summary.rpt reports/worst_max_path.rpt
R_lab4        := lab4  | run.tcl            |        | reports/analysis_summary.rpt reports/worst_max_path.rpt
R_lab5        := lab5  | run.tcl            |        | reports/analysis_summary.rpt reports/worst_max_path.rpt
R_lab6_base   := lab6  | run.tcl            |        | reports_base/analysis_summary.rpt reports_base/check_timing.rpt
R_lab6_fix    := lab6  | run_fix.tcl        |        | reports_fix/analysis_summary.rpt reports_fix/check_timing.rpt
R_lab7        := lab7  | run.tcl            |        | reports/analysis_summary.rpt reports/worst_min_path.rpt
R_lab8        := lab8  | run.tcl            |        | reports/analysis_summary.rpt reports/worst_min_path.rpt
R_lab9        := lab9  | run.tcl            |        | reports/analysis_summary_before.rpt reports/analysis_summary_after.rpt
R_lab10       := lab10 | run.tcl            |        | timing_noSI.rpt timing_SI.rpt
R_lab11       := lab11 | run_MMMC.tcl       |        | timing_noAOCV.rpt timing_AOCV.rpt
R_lab12       := lab12 | run_MMMC.tcl       |        | reports/analysis_summary.rpt
R_lab13       := lab13 | run_MMMC.tcl       |        | reports/analysis_summary.rpt reports/worst_max_path.rpt
R_lab14_svt   := lab14 | run.tcl            | VT=SVT | reports_SVT/analysis_summary.rpt
R_lab14_hvt   := lab14 | run.tcl            | VT=HVT | reports_HVT/analysis_summary.rpt
R_lab14_lvt   := lab14 | run.tcl            | VT=LVT | reports_LVT/analysis_summary.rpt
R_lab14_mixed := lab14 | run_mixed_vt.tcl   |        | reports_mixed/summary_after_swaps.rpt reports_mixed/aes_mixed_vt.v

RUNS := lab1 lab3 lab4 lab5 lab6_base lab6_fix lab7 lab8 lab9 lab10 lab11 lab12 lab13 \
        lab14_svt lab14_hvt lab14_lvt lab14_mixed

space := $(subst ,, )
f     = $(strip $(word $(2),$(subst |, ,$(subst $(space),~,$(R_$(1))))))
unsq  = $(strip $(subst ~, ,$(1)))

.PHONY: all run status clean list help check $(RUNS) lab6 lab14
.DEFAULT_GOAL := help

all: check
	@$(MAKE) --no-print-directory run
	@$(MAKE) --no-print-directory status

# lab6 and lab14 have several runs in the same directory: keep them sequential
run: lab1 lab3 lab4 lab5 lab6 lab7 lab8 lab9 lab10 lab11 lab12 lab13 lab14
lab6:  ; @$(MAKE) --no-print-directory lab6_base lab6_fix -j1
lab14: ; @$(MAKE) --no-print-directory lab14_svt lab14_hvt lab14_lvt lab14_mixed -j1

$(RUNS):
	@bash $(SCRIPTS)/run_lab.sh $@ \
	  "$(call unsq,$(call f,$@,1))" "$(call unsq,$(call f,$@,2))" \
	  "$(call unsq,$(call f,$@,3))" "$(call unsq,$(call f,$@,4))"

status:
	@bash $(SCRIPTS)/lab_status.sh $(RUNS)

check:
	@echo "== basicSTA lab check =="
	@command -v $(TEMPUS) >/dev/null && echo "tempus      : $$(command -v $(TEMPUS))" \
	  || echo "tempus      : NOT FOUND - source your Cadence setup (labs will be marked NOT_RUN)"
	@for f in basicSTA/libs/slowlib/slow.lib basicSTA/libs/slowlib/slow_HVT.lib basicSTA/libs/slowlib/slow_LVT.lib \
	          basicSTA/libs/MACRO/LIBERTY/pllclk.lib basicSTA/design_slow/dtmf_recvr_core/dtmf_recvr_core.v.gz \
	          $(SCRIPTS)/batch_wrap.tcl $(SCRIPTS)/reports.tcl; do \
	  [ -s $$f ] || { echo "MISSING     : $$f"; exit 1; }; done; echo "input files : ok"
	@[ -s basicSTA/libs/slowlib/fast.lib ] && echo "fast.lib    : found (min/max labs use it)" \
	  || echo "fast.lib    : not found - hold analysis uses slow.lib (see Labs_slow/README.md)"

list:
	@printf '%-12s %-6s %-18s %-7s %s\n' RUN LAB SCRIPT ENV EXPECTED-OUTPUTS
	@$(foreach r,$(RUNS),printf '%-12s %-6s %-18s %-7s %s\n' $(r) "$(call unsq,$(call f,$(r),1))" "$(call unsq,$(call f,$(r),2))" "$(call unsq,$(call f,$(r),3))" "$(call unsq,$(call f,$(r),4))";)

clean:
	rm -rf $(LAB_ROOT)/results
	cd $(LAB_ROOT) && rm -rf lab*/reports* lab*/timing_*.rpt lab*/noise.rpt lab*/*.log* lab*/*.cmd* \
	                  lab*/tempus.* lab*/.tempus* lab*/timingReports

help:
	@sed -n '2,10p' Makefile | sed 's/^# \{0,1\}//'
