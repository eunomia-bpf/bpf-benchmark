#!/bin/bash
set -e
cd /var/tmp/kprog-worktrees/kprog-aframe292
python3 kprog/arm64/test_helper_debug_parameters.py /var/tmp/kprog-tmp/aframe292/optimizer-region /var/tmp/kprog-tmp/aframe288/debug-named /workspaces/kprog-raw/aframe292/debug.json < /dev/null
