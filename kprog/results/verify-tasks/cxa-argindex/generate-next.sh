#!/bin/bash
set -eu
cd /var/tmp/kprog-worktrees/kprog-cxa-argindex
(ulimit -v 6291456; taskset -c 12 env ARCH=arm64 KERNEL_BTF=/workspaces/.agent-state/kprog-ck/build-arm64/vmlinux python3 kprog/verify/gen.py /workspaces/kprog-raw/cxa-argindex/next-requests.tsv /workspaces/kprog-raw/cxa-argindex/gen /var/tmp/kprog-tmp/cxa-argindex/gen 1)
