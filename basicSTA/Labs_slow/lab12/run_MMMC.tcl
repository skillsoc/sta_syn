###############################################################################
# Lab 12 : Multi-mode multi-corner (func/scan/test, slow/fast, RCMAX/RCMIN) + AOCV
#          dtmf_recvr_core on GPDK045 - tempus -stylus -files run_MMMC.tcl -log lab12.log
###############################################################################
set_distribute_host -local
set_multi_cpu_usage -local_cpu 2

read_mmmc ./MCMM_setup_correctAocv.tcl

read_netlist "../../design_slow/dtmf_recvr_core/dtmf_recvr_core.v.gz" ; # 8230 std cells + 4 macros
init_design

read_spef -rc_corner RCMAX "../../design_slow/dtmf_recvr_core/SPEF/corner_worst_RCMAX.spef.gz"
read_spef -rc_corner RCMIN "../../design_slow/dtmf_recvr_core/SPEF/corner_worst_RCMIN.spef.gz"

update_timing

report_timing -split_delay -fields {instance cell annotation aocv_derate delay incr_delay total_derate}
set_db timing_analysis_aocv true
report_timing -split_delay -fields {instance cell annotation aocv_derate delay incr_delay total_derate}
report_timing -retime path_slew_propagation

set reportDir reports
file mkdir $reportDir
report_analysis_summary                                   > ${reportDir}/analysis_summary.rpt
foreach v {func_slow_max} {
  report_timing -late  -view $v -max_slack 0 -max_paths 100 > ${reportDir}/setup_${v}.rpt
}
foreach v {func_fast_min scan_fast_min test_fast_min} {
  report_timing -early -view $v -max_slack 0 -max_paths 100 > ${reportDir}/hold_${v}.rpt
}
puts "Lab 12 done"
