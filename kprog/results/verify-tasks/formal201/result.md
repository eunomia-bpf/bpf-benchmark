Proof commits (production lines changed: 0):
1f049ad012 — Update ADD operand transition counts for current reader paths
0abf598efc — Align MUL dispatch temporaries with the current Clight export
d539bfa765 — Update caller entry scalar tail to the current exported sequence
7f1174e557 — Propagate ADD operand transition counts through prefix proofs
335e3bf6f0 — Propagate current MUL reader transition counts through its prefix
Focused builds: all eight changed modules passed; all 69 theorem names preserved.
ADD counts: STACK reader 92 -> 96; register RHS 119 -> 123; scalar LHS 86 -> 88; immediate evaluation 114 -> 118; register prefix 288 -> 294; immediate prefix 153 -> 157.
MUL counts: scalar LHS 110 -> 112; scalar RHS 105 -> 107; zero reader 56 -> 58; addend 63 -> 65; prefix 351 -> 357. Dispatch keeps 63 steps and uses thirteen current temporary identifiers.
Caller-entry scalar tail is the current exported sequence 9375.
Full make check at 335e3bf6f01a9354a916b7fc156538a9a98b78e0: completed, exit 2.
First failing obligation: Arm64CompareDispatch.lean:241:2. Further comparison obligations: 248:2, 262:2, 269:2, 276:2, 283:2, 297:2, 311:2, 318:2, 339:2.
Additional obligations: Arm64MulBody.lean:165:24; Arm64AddRegisterBody.lean:241:24; Arm64AddImmediateBody.lean:101:24; Arm64CiliumCallerHelperSetup.lean:150:19, :150:31, :150:64.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4787 -> 571/4787; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4 before -> after: 4/1/1 -> 4/1/1; six retained witness source hashes match.
Environment: CPUs 16-19; LEAN_NUM_THREADS=2; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; cargo bin first on PATH.
Raw evidence: /workspaces/kprog-raw/formal201/; check-evidence.tar.gz preserves every focused build and the completed predecessor and current full-check logs.
Exact next step: migrate Arm64CompareDispatch.lean:241:2 first, aligning comparison temporaries with the current export and preserving theorem names; cover the nine other comparison obligations above. Propagate the ADD/MUL prefix counts into their body and caller proofs, and update Arm64CiliumCallerHelperSetup.lean:150 to the current entry-scalar tail. Focused-build and commit each group, then run make check once.
Background jobs: none; wrapper PID 838446 completed. No pending output.
Blocker to full check: the proof obligations listed above.
Generated B: 0; comparisons: 0; stock-checker loads: 0; timing runs: 0.
