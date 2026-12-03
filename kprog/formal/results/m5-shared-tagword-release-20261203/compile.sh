set -e
D=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal26
for m in X86CallFrameClearWord X86CallFrameClear X86CallFrameComplete X86ReleaseOuterComplete X86ReleaseOuterCacheFrame; do
 python3 "$D/run.py" "$m-v1" /workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean -o ".lake/build/lib/lean/KProgFormal/ClightRefinement/$m.olean" "KProgFormal/ClightRefinement/$m.lean" < /dev/null
done
