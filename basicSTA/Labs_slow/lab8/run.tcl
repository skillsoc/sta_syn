###############################################################################
# Lab 8 : Min/Max (setup/hold) analysis - dtmf_recvr_core on GPDK045
#         tempus -stylus -files run.tcl -log lab8.log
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

report_timing -late  -split_delay -fields {instance cell arc transition load delay incr_delay arrival}
report_timing -early -split_delay -fields {instance cell arc transition load delay incr_delay arrival}

set reportDir reports
file mkdir $reportDir
source ../scripts/reports.tcl
puts "Lab 8 done"
