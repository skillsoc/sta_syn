###############################################################################
# Lab 3 : gcd on GPDK045 slow.lib
#         tempus -stylus -files run.tcl -log lab3.log
###############################################################################
set_multi_cpu_usage -local_cpu 2
set_table_style -no_frame_fix_width -nosplit

read_lib   ../../libs/slowlib/slow.lib

read_netlist "../../design_slow/gcd/gcd.v"
init_design

read_sdc ../../design_slow/gcd/gcd.sdc

update_timing -full

###################################
# Quick look at the design and the worst paths
###################################
puts "Instances in design: [sizeof_collection [get_cells -hier *]]"
report_clocks
report_timing -late  -split_delay -fields {instance cell arc transition load delay incr_delay arrival}
report_timing -early -split_delay -fields {instance cell arc transition load delay incr_delay arrival}

###################################
# Standard report set (../scripts/reports.tcl)
###################################
set reportDir reports
file mkdir $reportDir
source ../scripts/reports.tcl

puts "lab3 done - see ./${reportDir}"
