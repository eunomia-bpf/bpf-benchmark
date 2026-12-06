#!/bin/bash
set -eu
ulimit -v 6291456
exec taskset -c 8-19 python3 /var/tmp/kprog-worktrees/kprog-aframe241/kprog/arm64/test_optimizer_region.py /var/tmp/kprog-tmp/aframe241/optimizer-region /var/tmp/kprog-tmp/aframe241/tests-final /workspaces/kprog-raw/aframe241/tests-final.json
