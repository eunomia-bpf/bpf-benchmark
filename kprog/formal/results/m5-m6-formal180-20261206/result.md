Proof-only migration of first value-tag conditional dispatch and its dependent continuation.
f3fa49e3c2bd6564a27043aafa2de14e3ae42055 Migrate first value-tag conditional dispatch proof.
bf946344e19878634fbbf06aa8b72a001ca45879 Migrate first value-tag dispatch continuation proof.
All 19 theorem names preserved (Switch 13, Tag 6); production changes 0.
Count correction: f3fa49e3c2 commit text says 14; measured Switch theorem count is 13, preserved.
Application module/theorem counts before -> after and after each proof commit: Cilium 571/4787 -> 571/4787; BCC, Katran, OTel, Tetragon, Tracee each 0/0 -> 0/0.
Scoped O1/O2/O4 4/1/1 -> 4/1/1 (retained formal175 accounting).
Focused Switch attempt3 and Tag attempt2 builds passed (exit 0).
Ordered driver PID 511987 completed: closure exit 1; full lake build and make check not started. No active background jobs remain.
First failing obligation: KProgFormal/ClightRefinement/Arm64CiliumCallerConfigLdpMrtSecond.lean:24:2: actual label20 second value-tag statement changed
Exact next step: Migrate KProgFormal/ClightRefinement/Arm64CiliumCallerConfigLdpMrtSecond.lean:24:2 (second value-tag head decomposition), preserving theorem names; focused-build and commit, then resume closure, full lake build and make check in order.
Generated B 0; B comparisons 0; checker loads 0; timing runs 0.
Raw logs and ordered stage script: /workspaces/kprog-raw/formal180.
Completion: requested first dispatch and dependent tag proofs migrated; ordered closure recorded the next failing obligation.
Receipt snapshot commit: e56f6b39aa23c4cd39f93f35d1d924c473a5670b.
Final stage update is recorded in the following receipt commit.
