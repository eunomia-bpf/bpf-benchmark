set -e
D=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal28
cd /var/tmp/kprog-worktrees/kprog-formal28/kprog/formal
for m in X86CallFrameClearWord X86CallFrameClear X86CallFrameComplete X86ProducerHeaderSource; do
 rm -f ".lake/build/lib/lean/KProgFormal/ClightRefinement/$m.olean"
 python3 "$D/run.py" "$m-initial" /workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean -o ".lake/build/lib/lean/KProgFormal/ClightRefinement/$m.olean" "KProgFormal/ClightRefinement/$m.lean" < /dev/null
done
