#!/bin/bash
ulimit -c 0
raw=/workspaces/kprog-raw/aframe179
scratch=/var/tmp/kprog-tmp/aframe179
printf '%s\n' "$$" > "$raw/simplify-worker.pid"
run_phase() {
 phase=$1; shift
 (ulimit -v 6291456; /usr/bin/time -v -o "$raw/$phase.time" taskset -c 8-19 /usr/bin/opt-18 -debug-pass-manager "$@") > "$raw/$phase.log" 2>&1 < /dev/null
 rc=$?
 printf '%s\t%s\n' "$phase" "$rc" >> "$raw/phases.tsv"
 return "$rc"
}
run_phase state-simplify '-passes=function(early-cse,simplifycfg)' /var/tmp/kprog-tmp/aframe176/sliced.bc -o "$scratch/state-simplified.bc" || exit $?
run_phase promotion '-passes=function(mem2reg),default<O2>' "$scratch/state-simplified.bc" -o "$scratch/frontend.bc"
printf '%s\n' "$?" > "$raw/simplify.rc"
