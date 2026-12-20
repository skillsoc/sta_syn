###############################################################################
# Lab 14 : Multi-Vt - same aes netlist built from SVT, HVT or LVT cells
#          VT=SVT tempus -stylus -files run.tcl -log lab14_SVT.log
#          VT=HVT tempus -stylus -files run.tcl -log lab14_HVT.log
#          VT=LVT tempus -stylus -files run.tcl -log lab14_LVT.log
###############################################################################
set VT [expr {[info exists ::env(VT)] ? [string toupper $::env(VT)] : "SVT"}]
array set NETLIST {
  SVT ../../design_slow/aes/aes.v
  HVT ../../design_slow/aes/aes_HVT.v.gz
  LVT ../../design_slow/aes/aes_LVT.v.gz
}
if {![info exists NETLIST($VT)]} { error "VT must be SVT, HVT or LVT (got $VT)" }
puts "INFO: running aes with $VT cells : $NETLIST($VT)"

set_multi_cpu_usage -local_cpu 2
set_table_style -no_frame_fix_width -nosplit

# All three flavours are loaded: the netlist decides which cells are used,
# and later ECO swaps can move any instance between flavours.
read_lib ../../libs/slowlib/slow.lib ../../libs/slowlib/slow_HVT.lib ../../libs/slowlib/slow_LVT.lib

read_netlist $NETLIST($VT)
init_design

read_sdc  ../../design_slow/aes/aes.sdc
read_spef ../../design_slow/aes/SPEF/corner_worst_RCMAX.spef.gz

update_timing -full

set reportDir reports_$VT
file mkdir $reportDir
report_analysis_summary                                       > ${reportDir}/analysis_summary.rpt
report_constraint -all_violators                              > ${reportDir}/allviol.rpt
report_timing -late  -max_paths 1 -path_type full_clock \
              -split_delay -fields {instance cell arc transition load delay incr_delay arrival} \
                                                              > ${reportDir}/worst_setup.rpt
report_timing -early -max_paths 1 -path_type full_clock       > ${reportDir}/worst_hold.rpt
report_timing -late  -max_slack 0 -max_paths 1000 -nworst 1   > ${reportDir}/setup_viol.rpt

puts "Lab 14 ($VT) done - see ./$reportDir ; leakage: python3 ../../tools/slowlib_conversion/vt_leakage.py $NETLIST($VT) ../../libs/slowlib/slow*.lib"
