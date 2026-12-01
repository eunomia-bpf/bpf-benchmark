#!/bin/sh
# usage: regen_all.sh <app> <post-dir>: regenerate B for one recorded request into /var/tmp/kprog-tmp/frame/all/<app>/<post>
app=$1; post=$2
run=$(awk -F'\t' -v a=$app '$1==a {print $2}' /workspaces/repository/kprog/results/arm64-check6-20261201/frame/runs.tsv)
req=/workspaces/repository/corpus/results/$run/details/shim-logs/kprog-verdicts/$post
python3 /workspaces/repository/kprog/results/arm64-check6-20261201/frame/regen.py $req /var/tmp/kprog-tmp/frame/all/$app/$post 2>&1 | tail -1
