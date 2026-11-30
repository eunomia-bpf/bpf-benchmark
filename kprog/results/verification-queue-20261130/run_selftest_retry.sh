#!/bin/bash
set -euo pipefail
cd /workspaces/repository
suite=${1:?stock or native required}
if [ "$suite" = stock ]; then
    recipe=kprog/results/kernel-selftests-20261130/Makefile
    output=/workspaces/kprog-raw/perf/kernel-selftests-20261130/setup-retry-0449
    extra=(SUITES=test_progs)
else
    recipe=kprog/results/five-step-selftests-20261130/Makefile
    output=/workspaces/kprog-raw/perf/five-step-selftests-20261130/setup-retry-0449
    extra=()
fi
mkdir -p "$output"
date -u +%FT%TZ > "$output/controller-started"
git rev-parse HEAD > "$output/controller-source"
status=0
make -f "$recipe" OUTPUT="$output" "${extra[@]}" run > "$output/controller.log" 2>&1 || status=$?
printf '%s\n' "$status" > "$output/controller-exit-code"
date -u +%FT%TZ > "$output/controller-finished"
exit "$status"
