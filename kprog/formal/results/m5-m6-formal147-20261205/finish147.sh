#!/bin/bash
set -u
raw=/workspaces/kprog-raw/formal146
while [ ! -f "$raw/continuations147b.rc" ]; do sleep 2; done
status=$(cat "$raw/continuations147b.rc" < /dev/null)
if [ "$status" != 0 ]; then echo "$status" > "$raw/confirm147d.rc"; exit "$status"; fi
bash /workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh formal147 "$raw/continuations147-message.txt" kprog/formal/KProgFormal/ClightRefinement/Arm64CiliumCallerABIBase.lean kprog/formal/KProgFormal/ClightRefinement/Arm64CiliumCallerLinkedHelperSetup.lean kprog/formal/KProgFormal/ClightRefinement/Arm64CiliumCallerMOVContextGPR.lean kprog/formal/KProgFormal/ClightRefinement/Arm64CiliumCallerLinkedHelperEntry.lean kprog/formal/KProgFormal/ClightRefinement/Arm64CiliumCallerLinkedStackHelperEntry.lean kprog/formal/KProgFormal/ClightRefinement/Arm64CiliumCallerLinkedABIBase.lean kprog/formal/KProgFormal/ClightRefinement/Arm64CiliumCallerMOVABIBase.lean < /dev/null > "$raw/continuations147-commit.log" 2>&1
status=$?
if [ "$status" != 0 ]; then echo "$status" > "$raw/confirm147d.rc"; exit "$status"; fi
exec bash "$raw/confirm147d.sh" < /dev/null
