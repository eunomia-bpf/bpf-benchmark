#!/bin/bash
set -eu
export ARCH=arm64 KERNEL_BTF=/workspaces/.agent-state/kprog-ck/build-arm64/vmlinux
ulimit -v 6291456
taskset -c 12-13 python3 /workspaces/kprog-raw/cxa-tail70/generate.py
taskset -c 12-13 python3 /workspaces/kprog-raw/cxa-tail70/measure.py
