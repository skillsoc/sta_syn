###############################################################################
# batch_wrap.tcl - used by "make": runs one lab script non-interactively.
#   LAB_SCRIPT : lab script to source (run.tcl, run_MMMC.tcl, ...), relative to the lab dir
# Prints a LAB_STATUS line that run_lab.sh looks for, then exits Tempus with 0 / 1.
###############################################################################
set _lab_script $::env(LAB_SCRIPT)
puts "LAB_STATUS: STARTED $_lab_script in [pwd]"
if {[catch {uplevel #0 [list source $_lab_script]} _lab_err _lab_opts]} {
  puts "LAB_STATUS: TCL_ERROR $_lab_err"
  puts "LAB_STATUS: ERRORINFO [string map {"\n" " | "} [dict get $_lab_opts -errorinfo]]"
  exit 1
}
puts "LAB_STATUS: COMPLETED $_lab_script"
exit 0
