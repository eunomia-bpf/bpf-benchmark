#!/bin/bash
set -eu
raw=/workspaces/kprog-raw/xlsframe56
for value in -88 -80 -224 -192; do
  setsid nohup bash -c '
    ulimit -v 6291456
    exec taskset -c 8-19 /var/tmp/kprog-tmp/xlsframe51/venv/bin/python \
      /workspaces/repository/kprog/results/verify-tasks/xlsframe51/solve-paths.py \
      --source /var/tmp/kprog-tmp/xlsframe51/ir.json \
      --bits-source /workspaces/repository/kprog/results/verify-tasks/xlsframe49/frontiers.py \
      --candidates "/workspaces/kprog-raw/xlsframe53/candidate-$1.json" \
      --seed /workspaces/kprog-raw/xlsframe56/union-seed.json --iterations 25 \
      --output "/workspaces/kprog-raw/xlsframe56/frontier-$1.json"
  ' bash "$value" > "$raw/frontier-$value.log" 2>&1 < /dev/null &
  printf '%s\t%s\n' "$value" "$!"
done
