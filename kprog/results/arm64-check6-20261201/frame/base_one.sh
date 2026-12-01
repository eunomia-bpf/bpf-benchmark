#!/bin/sh
# usage: base_one.sh <app> <post-dir>: frame of the recorded B source (check 6 generator, old header) rebuilt with the same compile steps
app=$1; post=$2
run=$(awk -F'\t' -v a=$app '$1==a {print $2}' /workspaces/repository/kprog/results/arm64-check6-20261201/frame/runs.tsv)
taskset -c 12-15 /workspaces/repository/kprog/results/arm64-check6-20261201/frame/measure.sh $post $run base 2>&1 | tail -1 | sed "s/^/$app /"
