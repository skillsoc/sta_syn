###############################################################################
# Lab 14b : Mixed-Vt optimisation - start from the all-HVT aes (lowest leakage) and
#           swap only the cells on failing setup paths to SVT, then LVT if still failing.
#           tempus -stylus -files run_mixed_vt.tcl -log lab14_mixed.log
###############################################################################
set_multi_cpu_usage -local_cpu 2
set_table_style -no_frame_fix_width -nosplit

read_lib ../../libs/slowlib/slow.lib ../../libs/slowlib/slow_HVT.lib ../../libs/slowlib/slow_LVT.lib
read_netlist ../../design_slow/aes/aes_HVT.v.gz
init_design
read_sdc  ../../design_slow/aes/aes.sdc
read_spef ../../design_slow/aes/SPEF/corner_worst_RCMAX.spef.gz
update_timing -full

set reportDir reports_mixed
file mkdir $reportDir
report_analysis_summary > ${reportDir}/summary_start_HVT.rpt

# Return the instances on the N worst failing setup paths
proc failing_path_insts {n} {
  set insts {}
  foreach_in_collection p [report_timing -late -max_slack 0 -max_paths $n -nworst 1 -collection] {
    foreach_in_collection tp [get_property $p timing_points] {
      set c [get_cells -quiet -of_objects [get_property $tp pin]]
      if {[sizeof_collection $c]} { lappend insts [get_object_name $c] }
    }
  }
  return [lsort -unique $insts]
}

# HVT -> SVT -> LVT : strip the suffix to go to SVT, add _LVT to go to LVT
set swaps 0
foreach {from to} {_HVT "" "" _LVT} {
  for {set iter 0} {$iter < 5} {incr iter} {
    set insts [failing_path_insts 200]
    if {![llength $insts]} { break }
    set n 0
    foreach i $insts {
      set ref [get_property [get_cells $i] ref_name]
      if {$from eq "_HVT" && [string match *_HVT $ref]} {
        set new [string range $ref 0 end-4]
      } elseif {$from eq "" && ![string match *_?VT $ref]} {
        set new ${ref}_LVT
      } else { continue }
      eco_update_cell -insts $i -cells $new
      incr n; incr swaps
    }
    update_timing
    puts "INFO: pass [expr {$from eq "_HVT" ? "HVT->SVT" : "SVT->LVT"}] iter $iter : $n cells swapped"
    if {$n == 0} { break }
  }
}
puts "INFO: total Vt swaps = $swaps"

report_analysis_summary > ${reportDir}/summary_after_swaps.rpt
write_netlist ${reportDir}/aes_mixed_vt.v
puts "Lab 14b done - leakage: python3 ../../tools/slowlib_conversion/vt_leakage.py ${reportDir}/aes_mixed_vt.v ../../libs/slowlib/slow*.lib"
