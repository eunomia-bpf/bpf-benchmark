#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xframetr || exit 2
ulimit -v 6291456
taskset -c 8-19 python3 -u kprog/verify/gen.py /workspaces/kprog-raw/xframetr/requests.tsv /workspaces/kprog-raw/xframetr/gen /var/tmp/kprog-tmp/xframetr 3 < /dev/null
echo $? > /workspaces/kprog-raw/xframetr/generation.rc
