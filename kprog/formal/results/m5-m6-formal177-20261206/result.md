Proof-only migration of the linked LDP width, setup, overlap and fault source execution.
6174decaeacca094c2a3010f7ebab9d026badb46 ldp-width; Cilium 571/4787, other applications 0/0.
f966546005762704bae9abcbd755dec4059d532b ldp-setup; Cilium 571/4787, other applications 0/0.
cc58ebe9018caf1881778d9b50249e6d96fd81d1 ldp-overlap; Cilium 571/4787, other applications 0/0.
89636bd431dc56577db7906307fe06eb8734bf45 ldp-fault; Cilium 571/4787, other applications 0/0.
All existing theorem names preserved across four modules; production changes 0.
Application module/theorem counts before -> after: Cilium 571/4787 -> 571/4787; BCC, Katran, OTel, Tetragon, Tracee each 0/0 -> 0/0.
Scoped O1/O2/O4 4/1/1 -> 4/1/1 (retained formal175 accounting).
Focused width, setup, overlap and fault builds passed (exit 0).
Ordered closure attempts 1-4 each stopped at the next obligation; full build and make check not started.
Latest ordered driver PID 478713 completed with closure exit 1. No active background jobs remain.
First failing obligation: KProgFormal/ClightRefinement/Arm64CiliumCallerConfigLdpReadHead.lean:26:2: actual label20 pair-load access changed
Dependent ReadHead source route equality also fails at line 67:99.
Exact next step: migrate ReadHead Parts decomposition from ConfigLdpPre.access, then its route source equality and dependent tag/source/route execution proofs; preserve names, focused-build and commit, then run closure, full lake build and make check in order.
Generated B 0; B comparisons 0; checker loads 0; timing runs 0.
Raw logs and stage scripts: /workspaces/kprog-raw/formal177. Evidence snapshot: kprog/formal/results/m5-m6-formal177-20261206/evidence.tar.gz.
Temporary proof source backups were removed; paths are listed in source-copy-cleanup.txt.
