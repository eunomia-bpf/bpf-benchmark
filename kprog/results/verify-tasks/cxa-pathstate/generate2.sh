#!/bin/bash
set -eu
cd /var/tmp/kprog-worktrees/kprog-cxa-pathstate
(ulimit -v 6291456; taskset -c 12 env ARCH=arm64 KERNEL_BTF=/workspaces/.agent-state/kprog-ck/build-arm64/vmlinux python3 kprog/verify/gen.py /workspaces/kprog-raw/cxa-pathstate/requests.tsv /workspaces/kprog-raw/cxa-pathstate/gen2 /var/tmp/kprog-tmp/cxa-pathstate/gen2 1)
