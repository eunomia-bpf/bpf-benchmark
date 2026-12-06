#!/bin/bash
set -eu
ulimit -v 6291456
exec taskset -c 8-19 python3 /var/tmp/kprog-worktrees/kprog-aframe238/kprog/arm64/test_optimizer_region.py /var/tmp/kprog-tmp/aframe238/optimizer-region /var/tmp/kprog-tmp/aframe238/tests /workspaces/kprog-raw/aframe238/tests.json
