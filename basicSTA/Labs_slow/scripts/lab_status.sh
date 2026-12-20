#!/usr/bin/env bash
###############################################################################
# lab_status.sh <run> [<run> ...]
# Builds results/status.md and results/status.csv from results/<run>.status,
# prints the table, and exits 1 if any run is not PASS (so "make all" fails visibly).
###############################################################################
root=$(cd "$(dirname "$0")/.." && pwd); res=$root/results; mkdir -p "$res"
md=$res/status.md; csv=$res/status.csv
get() { grep -m1 "^$2=" "$1" 2>/dev/null | cut -d= -f2-; }
pass=0; bad=0; notrun=0
{
  echo "# basicSTA lab status"; echo
  echo "Generated: $(date '+%Y-%m-%d %H:%M:%S') on $(hostname)  "
  echo "Tempus: $(command -v ${TEMPUS:-tempus} || echo 'not found in PATH')"; echo
  echo "| Run | Lab | Script | Executed | Status | Errors | Warnings | Time (s) | Note | Log |"
  echo "|---|---|---|---|---|---|---|---|---|---|"
} > "$md"
echo "run,lab,script,env,executed,status,errors,warnings,seconds,date,note,log" > "$csv"
printf '\n%-12s %-6s %-22s %-9s %-8s %6s %8s %8s  %s\n' RUN LAB SCRIPT EXECUTED STATUS ERRORS WARNINGS TIME NOTE
printf '%.0s-' {1..110}; echo
for r in "$@"; do
  f=$res/$r.status
  if [ -f "$f" ]; then
    lab=$(get $f lab); sc=$(get $f script); env=$(get $f env); s=$(get $f status)
    e=$(get $f errors); w=$(get $f warnings); t=$(get $f seconds); d=$(get $f date); n=$(get $f note); l=$(get $f log)
  else
    lab=-; sc=-; env=; s=NOT_RUN; e=-; w=-; t=-; d=-; n="not executed yet (make $r)"; l=-
  fi
  case $s in PASS) ex=yes; pass=$((pass+1));; NOT_RUN) ex=no; notrun=$((notrun+1));; *) ex=yes; bad=$((bad+1));; esac
  [ "$s" = TIMEOUT ] && ex=partial
  icon=$( case $s in PASS) echo "✅ PASS";; ERRORS) echo "⚠️ ERRORS";; NOT_RUN) echo "⏸ NOT_RUN";; *) echo "❌ $s";; esac )
  echo "| $r | $lab | $sc${env:+ ($env)} | $ex | $icon | $e | $w | $t | ${n//|//} | $l |" >> "$md"
  echo "\"$r\",\"$lab\",\"$sc\",\"$env\",\"$ex\",\"$s\",\"$e\",\"$w\",\"$t\",\"$d\",\"${n//\"/\'}\",\"$l\"" >> "$csv"
  printf '%-12s %-6s %-22s %-9s %-8s %6s %8s %8s  %s\n' "$r" "$lab" "$sc${env:+ $env}" "$ex" "$s" "$e" "$w" "$t" "${n:0:60}"
done
total=$#
{ echo; echo "**Summary:** $pass/$total passed, $bad with problems, $notrun not executed."; } >> "$md"
echo; echo "Summary: $pass/$total passed, $bad with problems, $notrun not executed"
echo "Status sheet: Labs_slow/results/status.md  (CSV: Labs_slow/results/status.csv)"
[ $bad -eq 0 ] && [ $notrun -eq 0 ]
