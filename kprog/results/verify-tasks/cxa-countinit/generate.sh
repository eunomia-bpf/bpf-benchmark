#!/bin/bash
set -eu
export ARCH=arm64 KERNEL_BTF=/workspaces/.agent-state/kprog-ck/build-arm64/vmlinux
ulimit -v 6291456
exec taskset -c 12-13 python3 /var/tmp/kprog-worktrees/kprog-cxa-ucmp14/kprog/verify/gen.py /workspaces/kprog-raw/cxa-countinit/requests.tsv /workspaces/kprog-raw/cxa-countinit/gen /var/tmp/kprog-tmp/cxa-countinit/generation 1
