D=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal28
cd /var/tmp/kprog-worktrees/kprog-formal28/kprog/formal
rm -f .lake/build/lib/lean/KProgFormal/ClightRefinement/X86ProducerCacheAllocation.olean
python3 "$D/run.py" X86ProducerCacheAllocation-initial /workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean -o .lake/build/lib/lean/KProgFormal/ClightRefinement/X86ProducerCacheAllocation.olean KProgFormal/ClightRefinement/X86ProducerCacheAllocation.lean < /dev/null
