###############################################################################
# Lab 13 : Signoff-style MMMC - OCV + CPPR + AOCV + SI + DRV view, multi-Vt libraries
#          dtmf_recvr_core on GPDK045 - tempus -stylus -files run_MMMC.tcl -log lab13.log
###############################################################################
set_distribute_host -local
set_multi_cpu_usage -local_cpu 2

read_mmmc ./MCMM_setup_correctAocv.tcl

read_netlist "../../design_slow/dtmf_recvr_core/dtmf_recvr_core.v.gz" ; # 8230 std cells + 4 macros
init_design

read_spef -rc_corner RCMAX    "../../design_slow/dtmf_recvr_core/SPEF/corner_worst_RCMAX.spef.gz"
read_spef -rc_corner RCMIN    "../../design_slow/dtmf_recvr_core/SPEF/corner_worst_RCMIN.spef.gz"
read_spef -rc_corner RCMAXDRV "../../design_slow/dtmf_recvr_core/SPEF/corner_worst_RCMAX.spef.gz"

update_timing

report_timing -split_delay -fields {instance cell annotation aocv_derate delay incr_delay total_derate}
set_db timing_analysis_aocv true

set_db timing_analysis_type ocv
set_db timing_analysis_cppr both

set_db delaycal_enable_si true
set_db si_glitch_enable_report true
set_db si_delay_separate_on_data true
set_db si_delay_enable_double_clocking_check true
set_db si_delay_enable_report true

report_timing -split_delay -fields {instance cell annotation aocv_derate delay incr_delay total_derate}
report_timing -retime path_slew_propagation

set reportDir reports
file mkdir $reportDir
source ../scripts/reports.tcl

#####################
# ECO examples (multi-Vt libraries are loaded, so both buffering and Vt swaps are possible)
#####################
# Fix a hold violation with a delay cell:
#   eco_add_repeater -pins TDSP_CORE_INST/PROG_BUS_MACH_INST/data_out_reg[1]/D -cells DLY1X1
# Speed up a setup-critical cell by swapping it to LVT (same footprint, same pins):
#   eco_update_cell -insts <instance> -cells <CELL>_LVT
puts "Lab 13 done"
