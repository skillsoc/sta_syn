###############################################################################
# Lab 9 : Hold analysis and hold fixing - dtmf_recvr_core on GPDK045
#         tempus -stylus -files run.tcl -log lab9.log
###############################################################################
set_multi_cpu_usage -local_cpu 2
set_table_style -no_frame_fix_width -nosplit

################################
# Min/Max libraries
#   late (setup) : slow.lib  (1.08V, 125C)
#   early (hold) : fast.lib  (GPDK045 fast corner) - copy it to ../../libs/slowlib/fast.lib.
#                  Until it is there, slow.lib is used for both and the script says so.
################################
set SLOW_LIB ../../libs/slowlib/slow.lib
set FAST_LIB ../../libs/slowlib/fast.lib
if {[file exists $FAST_LIB]} {
  read_lib   -max_libs  $SLOW_LIB
  read_lib   -min_libs  $FAST_LIB
} else {
  puts "INFO: $FAST_LIB not found - slow.lib is used for both setup and hold"
  read_lib   $SLOW_LIB
}
read_lib   ../../libs/MACRO/LIBERTY/pllclk.lib
read_lib   ../../libs/MACRO/LIBERTY/ram_256x16A.lib   ../../libs/MACRO/LIBERTY/rom_512x16A.lib

read_netlist "../../design_slow/dtmf_recvr_core/dtmf_recvr_core.v.gz"
init_design

read_sdc ../../design_slow/dtmf_recvr_core/dtmf_recvr_core.sdc

update_timing -full

set reportDir reports
file mkdir $reportDir

###################################
# 1. Where are the hold problems?
###################################
report_analysis_summary                                              > ${reportDir}/analysis_summary_before.rpt
report_constraint -all_violators                                     > ${reportDir}/allviol_before.rpt
report_timing -early -max_slack 0 -max_paths 200 -nworst 1           > ${reportDir}/hold_viol_before.rpt
report_timing -early -max_paths 5 -path_type full_clock -split_delay \
              -fields {instance cell arc transition load delay incr_delay arrival}

###################################
# 2. Fix one hold violation by hand (see README)
#    Pick an endpoint from hold_viol_before.rpt and pad its D pin with a delay cell:
#      eco_add_repeater -pins <INST>/D -cells DLY1X1
#    slow.lib delay cells: DLY1X1 DLY2X1 DLY3X1 DLY4X1 (and X4 versions), HOLDX1
###################################
# eco_add_repeater -pins TDSP_CORE_INST/PROG_BUS_MACH_INST/data_out_reg[1]/D -cells DLY1X1

###################################
# 3. Re-time and compare
###################################
update_timing
report_analysis_summary                                              > ${reportDir}/analysis_summary_after.rpt
report_timing -early -max_slack 0 -max_paths 200 -nworst 1           > ${reportDir}/hold_viol_after.rpt
puts "Lab 9 done"
