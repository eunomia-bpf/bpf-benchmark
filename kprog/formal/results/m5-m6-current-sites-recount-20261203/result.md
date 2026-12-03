# formal75 result

41fd2578abfb7dfb83819eed17f51e0532efb659 Bind source-site proofs to current exported Clight statements
ad547214639309f9be28b7de3a67f39ed23f69f2 Migrate dependent proofs to current exported statements and temporaries
805b073e43623909dc6a0e172a5f271300ce9675 Migrate carry and caller dependencies to the current Clight export
1eefecb070768ef1dcac046f86a78e40a3ab657d Migrate exported classifier and caller continuation bindings
59d270efed6a101863b3c29e97bc6c210ea982a4 Migrate flag and caller observer proofs to current exports
ff62c4f558a0cca6f2161cb457ebda37d98fbdc7 Mark exported global-memory definitions noncomputable
68d9a34c7f68cf3d62508e9e10a6d21e286b77ab Complete prefix metadata and shift flag export bindings

Production code delta: 0. Proof modules migrated: 30.
Application-named proof modules/declarations before -> after:
Cilium 568/4717 -> 568/4717.
BCC, Katran, OTel, Tetragon, Tracee each 0/0 -> 0/0.
O1/O2/O4 retained scoped witnesses 4/1/1 -> 4/1/1; new complete obligations 0/0/0.
Source filter: 309 native-step signatures, 204 with Clight transitions in 262 modules.
Retirement audit: all 662 listed paths absent; additional removals 0; all 1240 frozen hashes match.

Completed checks: sites=0, lake=1, downstream=0, lake2=1, dependents=0, lake3=1, continuation=0, lake4=1, observers=0, lake5=1, globals=0, lake6=1, flags=0.
Whole-package passing-build closure remains open.
Active unfinished command labels: lake7.
Exact next step: consume lake7.json and lake7.log; migrate the newly reached Arm64ProducerInputs definitions and any further recorded failures, then run lake build and make check. The five-flag focused build already passes.
Start from KProgFormal/ClightRefinement/Arm64ProducerInputs.lean:41 (the existing definitions need the exported-data noncomputable migration), then consume all lake7 failures, rerun the full lake build and make check. The current driver next5.sh records the commands.
Live PIDs and commands:
3148362 bash /workspaces/kprog-raw/formal75/next5.sh 
3158030 bash /workspaces/kprog-raw/formal75/build.sh lake7 lake build 
3158031 python3 /workspaces/kprog-raw/formal75/monitor.py lake7 lake build 
3158032 lake build 
3158338 /root/.elan/toolchains/leanprover--lean4---v4.35.0/bin/lean -DElab.async=false -j1 /workspaces/repository/kprog/formal/KProgFormal/ClightRefinement/X86LogicFlagStores.lean -o /workspaces/repository/kprog/formal/.lake/build/lib/lean/KProgFormal/ClightRefinement/X86LogicFlagStores.olean -i /workspaces/repository/kprog/formal/.lake/build/lib/lean/KProgFormal/ClightRefinement/X86LogicFlagStores.ilean -c /workspaces/repository/kprog/formal/.lake/build/ir/KProgFormal/ClightRefinement/X86LogicFlagStores.c --setup /workspaces/repository/kprog/formal/.lake/build/ir/KProgFormal/ClightRefinement/X86LogicFlagStores.setup.json --json 
3159888 /bin/bash /workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean -j1 /workspaces/repository/kprog/formal/KProgFormal/ClightRefinement/X86ShiftWriteback.lean -o /workspaces/repository/kprog/formal/.lake/build/lib/lean/KProgFormal/ClightRefinement/X86ShiftWriteback.olean -i /workspaces/repository/kprog/formal/.lake/build/lib/lean/KProgFormal/ClightRefinement/X86ShiftWriteback.ilean -c /workspaces/repository/kprog/formal/.lake/build/ir/KProgFormal/ClightRefinement/X86ShiftWriteback.c --setup /workspaces/repository/kprog/formal/.lake/build/ir/KProgFormal/ClightRefinement/X86ShiftWriteback.setup.json --json 
3159892 flock -x 8 
Expected finish: 2026-12-03 23:50Z (estimate from the current long proof; newly reached dependencies can extend it).
No verifier load or timing run was performed.
