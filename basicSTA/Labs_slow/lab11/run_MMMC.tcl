###############################################################################
# Lab 11 : MMMC basics + AOCV - dtmf_recvr_core on GPDK045 slow.lib
#          tempus -stylus -files run_MMMC.tcl -log lab11.log
###############################################################################
set_multi_cpu_usage -local_cpu 2

read_mmmc ./single_setup_correctAocv.tcl

read_netlist "../../design_slow/dtmf_recvr_core/dtmf_recvr_core.v.gz" ; # 8230 std cells + 4 macros
init_design

read_spef -rc_corner RCMAX "../../design_slow/dtmf_recvr_core/SPEF/corner_worst_RCMAX.spef.gz"

update_timing

report_timing -split_delay -fields {instance cell annotation aocv_derate delay incr_delay total_derate} > timing_noAOCV.rpt
set_db timing_analysis_aocv true
report_timing -split_delay -fields {instance cell annotation aocv_derate delay incr_delay total_derate} > timing_AOCV.rpt

puts "Lab 11 done - compare timing_noAOCV.rpt and timing_AOCV.rpt"
