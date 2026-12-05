#!/bin/bash
export PATH=$HOME/.elan/bin:$PATH LEAN_NUM_THREADS=2
cd /workspaces/repository
for m in Arm64CiliumCallerMOVR30Word Arm64CiliumCallerMOVR30Tag Arm64CiliumCallerMOVReturnCache Arm64CiliumCallerMOVMemoryWriterPrefix; do
 (cd kprog/formal; taskset -c 16-19 lake build KProgFormal.ClightRefinement.$m) > /workspaces/kprog-raw/formal121/$m.log 2>&1 < /dev/null
 rc=$?; echo "$rc" > /workspaces/kprog-raw/formal121/$m.rc
 if [ "$rc" != 0 ]; then echo "$m exit $rc"; continue; fi
 printf 'Align %s with current exported execution\n' "$m" > /workspaces/kprog-raw/formal121/message.txt
 /workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh formal121 /workspaces/kprog-raw/formal121/message.txt kprog/formal/KProgFormal/ClightRefinement/$m.lean > /workspaces/kprog-raw/formal121/$m-commit.log 2>&1 || exit 1
 git log -1 --format='%H' >> /workspaces/kprog-raw/formal121/commits.txt
 git log -1 --format='%h %s'
done
