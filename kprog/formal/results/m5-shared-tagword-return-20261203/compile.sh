set -e
D=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal27
cd /var/tmp/kprog-worktrees/kprog-formal27/kprog/formal
for m in X86CallFrameClearWord X86CallFrameClear X86CallFrameComplete X86ReleaseByteComplete X86ReleaseByteCompleteFrame X86ReleaseOuterComplete X86ReleaseOuterCacheFrame X86ReleaseReturn X86ReleaseReturnCacheFrame; do
 rm -f ".lake/build/lib/lean/KProgFormal/ClightRefinement/$m.olean"
 python3 "$D/run.py" "$m-v2" /workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean -o ".lake/build/lib/lean/KProgFormal/ClightRefinement/$m.olean" "KProgFormal/ClightRefinement/$m.lean" < /dev/null
done
