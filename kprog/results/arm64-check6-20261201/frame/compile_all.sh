#!/bin/sh
# usage: compile_all.sh <app> <post-dir> : compile the regenerated B (frame/regen_all.sh output) and print its frame
app=$1; post=$2
taskset -c 12-15 /workspaces/repository/kprog/results/arm64-check6-20261201/frame/compile.sh /var/tmp/kprog-tmp/frame/all/$app/$post 2>&1 | tail -1 | sed "s/^/$app /"
