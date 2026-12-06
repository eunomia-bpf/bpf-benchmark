#!/bin/bash
set -eu
raw=/workspaces/kprog-raw/xlsframe53
for value in -88 -80 -224 -192 -172; do
  setsid nohup taskset -c 8-19 /var/tmp/kprog-tmp/xlsframe51/venv/bin/python \
    /workspaces/repository/kprog/results/verify-tasks/xlsframe51/solve-paths.py \
    --source /var/tmp/kprog-tmp/xlsframe51/ir.json \
    --bits-source /workspaces/repository/kprog/results/verify-tasks/xlsframe49/frontiers.py \
    --candidates "$raw/candidate-$value.json" \
    --seed "$raw/continuation-seed.json" --iterations 25 \
    --output "$raw/frontier-$value.json" \
    > "$raw/frontier-$value.log" 2>&1 < /dev/null &
  printf '%s\t%s\n' "$value" "$!"
done
