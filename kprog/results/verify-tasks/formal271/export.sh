#!/bin/bash
set -e
export LEAN_NUM_THREADS=2
exec taskset -c 16-19 python3 /workspaces/kprog-raw/formal271/stage.py export make KProgFormal/Clight/X86ProgramProfile.lean
