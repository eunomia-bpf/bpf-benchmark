#!/bin/bash
set -eu
ulimit -v 6291456
export ARCH=arm64 KERNEL_BTF=/workspaces/.agent-state/kprog-ck/build-arm64/vmlinux
exec taskset -c 10-11 python3 /var/tmp/kprog-worktrees/kprog-cxa-tailinterval/kprog/verify/gen.py /workspaces/kprog-raw/cxa-tailinterval/requests.tsv /workspaces/kprog-raw/cxa-tailinterval/gen /var/tmp/kprog-tmp/cxa-tailinterval/gen 1
