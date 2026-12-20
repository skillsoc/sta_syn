#!/usr/bin/env bash
###############################################################################
# run_lab.sh <run_name> <lab_dir> <script> "<ENV=VAL ...>" "<expected outputs ...>"
# Runs one lab in Tempus (batch), then writes results/<run_name>.status:
#   PASS     script completed, no **ERROR lines, all expected reports written
#   ERRORS   script completed but Tempus printed **ERROR lines
#   FAIL     script stopped (Tcl error / crash) or expected reports missing
#   TIMEOUT  ran longer than TIMEOUT seconds
#   NOT_RUN  tempus not found
# Always exits 0 so "make all" carries on; "make status" decides the final exit code.
###############################################################################
set -u
name=$1; labdir=$2; script=$3; runenv=${4:-}; outputs=${5:-}
root=$(cd "$(dirname "$0")/.." && pwd)              # Labs_slow
res=$root/results; mkdir -p "$res/logs"
log=$res/logs/$name.log; st=$res/$name.status
TEMPUS=${TEMPUS:-tempus}; TEMPUS_OPTS=${TEMPUS_OPTS:--stylus -no_gui}; TIMEOUT=${TIMEOUT:-3600}

write_status() { # status errors warnings seconds note
  {
    echo "run=$name"; echo "lab=$labdir"; echo "script=$script"; echo "env=$runenv"
    echo "status=$1"; echo "errors=$2"; echo "warnings=$3"; echo "seconds=$4"
    echo "log=results/logs/$name.log"; echo "date=$(date '+%Y-%m-%d %H:%M:%S')"
    echo "note=$5"
  } > "$st"
  printf '[%-12s] %-8s errors=%-4s warnings=%-5s %4ss  %s\n' "$name" "$1" "$2" "$3" "$4" "$5"
}

if ! command -v "$TEMPUS" >/dev/null 2>&1; then
  write_status NOT_RUN - - 0 "'$TEMPUS' not found in PATH (source the Cadence setup first)"; exit 0
fi

cd "$root/$labdir" || { write_status FAIL - - 0 "lab directory $labdir missing"; exit 0; }
for o in $outputs; do rm -f "$o"; done                 # never accept stale reports
rm -f "$log" "$log.stdout"                              # ...or a stale log

echo "[$name] running $labdir/$script ${runenv:+($runenv)} -> $log"
tcmd=(); command -v timeout >/dev/null 2>&1 && tcmd=(timeout "$TIMEOUT")
start=$(date +%s)
# shellcheck disable=SC2086
env $runenv LAB_SCRIPT="$script" "${tcmd[@]}" $TEMPUS $TEMPUS_OPTS \
    -files "$root/scripts/batch_wrap.tcl" -log "$log" < /dev/null > "$log.stdout" 2>&1
rc=$?
secs=$(( $(date +%s) - start ))
[ -s "$log" ] || cp "$log.stdout" "$log"               # some installs only write stdout
src="$log"; grep -q 'LAB_STATUS:' "$log" 2>/dev/null || src="$log.stdout"   # one source: no double counting

errs=$(grep -cE '^\*\*ERROR' "$src" 2>/dev/null); errs=${errs:-0}
warns=$(grep -cE '^\*\*WARN' "$src" 2>/dev/null); warns=${warns:-0}
first_err=$(grep -hE '^\*\*ERROR|LAB_STATUS: TCL_ERROR' "$src" 2>/dev/null | head -1 | tr -d '\r' | cut -c1-160 | tr '|' '/')
missing=""; for o in $outputs; do [ -s "$o" ] || missing="$missing $o"; done

if [ $rc -eq 124 ]; then
  write_status TIMEOUT "$errs" "$warns" "$secs" "killed after ${TIMEOUT}s"
elif ! grep -q 'LAB_STATUS: COMPLETED' "$src" 2>/dev/null; then
  write_status FAIL "$errs" "$warns" "$secs" "${first_err:-script did not complete (exit code $rc)}"
elif [ -n "$missing" ]; then
  write_status FAIL "$errs" "$warns" "$secs" "missing outputs:$missing"
elif [ "$errs" -gt 0 ]; then
  write_status ERRORS "$errs" "$warns" "$secs" "$first_err"
else
  write_status PASS 0 "$warns" "$secs" "ok"
fi
exit 0
