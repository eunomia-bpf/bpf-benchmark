#!/bin/bash
set -eu
export ARCH=arm64 KERNEL_BTF=/workspaces/.agent-state/kprog-ck/build-arm64/vmlinux
ulimit -v 6291456
exec taskset -c 12-13 python3 /workspaces/kprog-raw/cxa-count15/generate-copy.py
