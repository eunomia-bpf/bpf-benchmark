#!/bin/sh
d=/workspaces/repository/kprog/results/arm64-check6-20261201/frame
if [ "$1" = new ]; then $d/compile_all.sh $2 $3; else $d/base_one.sh $2 $3; fi | sed "s/^/$1 /"
