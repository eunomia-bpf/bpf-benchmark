#!/bin/bash
# Extract the sources of the arm64 05-29/30 state (commit bd6fae74be) into a scratch directory with git archive.
# Nothing is checked out. Result directories of the commit are left out. Usage: fetch.sh SCRATCH_DIR
set -eu
C=bd6fae74be
D=$1
install -d "$D"
cd /workspaces/repository
git archive "$C" native-sim module bpfopt/shim vendor/bpf runner corpus micro Makefile \
  | tar -x -C "$D" --exclude='corpus/results' --exclude='micro/results'
echo "extracted $C into $D"
