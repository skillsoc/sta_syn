###############################################################################
# Lab 6 : Constraint debugging - dtmf_recvr_core with the as-delivered SDC
#         tempus -stylus -files run.tcl -log lab6_base.log
###############################################################################
set_multi_cpu_usage -local_cpu 2
set_table_style -no_frame_fix_width -nosplit

read_lib   ../../libs/slowlib/slow.lib
read_lib   ../../libs/MACRO/LIBERTY/pllclk.lib
read_lib   ../../libs/MACRO/LIBERTY/ram_256x16A.lib   ../../libs/MACRO/LIBERTY/rom_512x16A.lib

read_netlist "../../design_slow/dtmf_recvr_core/dtmf_recvr_core.v.gz"
init_design

read_sdc ../../design_slow/dtmf_recvr_core/dtmf_recvr_core.sdc

update_timing -full

set reportDir reports_base
file mkdir $reportDir
check_timing -verbose               > ${reportDir}/check_timing.rpt
report_clocks                       > ${reportDir}/clocks.rpt
report_case_analysis                > ${reportDir}/case_analysis.rpt
report_analysis_coverage            > ${reportDir}/coverage.rpt
report_analysis_summary             > ${reportDir}/analysis_summary.rpt
report_constraint -all_violators    > ${reportDir}/allviol.rpt
report_timing -late  -max_paths 20 -nworst 1 -path_type full_clock > ${reportDir}/worst_max_path.rpt
report_timing -early -max_paths 20 -nworst 1 -path_type full_clock > ${reportDir}/worst_min_path.rpt

puts "Lab 6 (base) done - compare ./reports_base with ./reports_fix"
