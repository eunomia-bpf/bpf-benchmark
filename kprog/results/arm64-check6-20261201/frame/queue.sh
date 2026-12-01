#!/bin/sh
# usage: queue.sh <jobs file: "new|base app post"> <log> : two compiles at a time, one result line per job appended to <log>
d=/workspaces/repository/kprog/results/arm64-check6-20261201/frame
cat "$1" | xargs -P 2 -L 1 sh -c 'if [ "$0" = new ]; then '$d'/compile_all.sh "$1" "$2"; else '$d'/base_one.sh "$1" "$2"; fi | sed "s/^/$0 /" >> '"$2"
