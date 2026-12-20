###############################################################################
# Lab 10 : Parasitics (SPEF) and signal integrity - dtmf_recvr_core on GPDK045
#          tempus -stylus -files run.tcl -log lab10.log
###############################################################################
set_multi_cpu_usage -local_cpu 2
set_table_style -no_frame_fix_width -nosplit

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

read_sdc  ../../design_slow/dtmf_recvr_core/dtmf_recvr_core.sdc
read_spef ../../design_slow/dtmf_recvr_core/SPEF/corner_worst_CMAX.spef.gz

update_timing -full
report_annotated_parasitics
report_timing -split_delay -fields {instance cell arc transition load delay incr_delay arrival} > timing_noSI.rpt

################################
# Turn on SI (crosstalk delay + glitch)
################################
set_db delaycal_enable_si true
set_db si_glitch_enable_report true
set_db si_delay_separate_on_data true
set_db si_delay_enable_report true

update_timing -full
report_timing -split_delay -fields {instance cell arc transition load delay incr_delay arrival} > timing_SI.rpt
report_noise -out_file noise.rpt

puts "Lab 10 done - compare timing_noSI.rpt and timing_SI.rpt, glitches in noise.rpt"
