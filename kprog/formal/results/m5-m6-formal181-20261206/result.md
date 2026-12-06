Proof-only migration of second value-tag decomposition, conditional dispatch, and dependent continuation.
77e6630c3b38bdf8384833264593670deada403e Migrate second value-tag decomposition and conditional dispatch proof.
a1362f1bb02f6d602e872d6fc9b20eb7f41eb530 Migrate second value-tag continuation proof.
65a2a41d3a21b6dd468ada739722b41ad4fa6de6 Migrate pair-load body tag facts and width composition.
4a57ffc4a84166db6f5a78ee731b526b6d11871f Migrate label24 width-call return temporary proofs.
All 39 theorem names preserved (Second 21, SecondDone 7, Body 4, Width24 7); production changes 0.
Application module/theorem counts before -> after and after each proof commit: Cilium 571/4787 -> 571/4787; BCC, Katran, OTel, Tetragon, Tracee each 0/0 -> 0/0.
Scoped O1/O2/O4 4/1/1 -> 4/1/1 (retained formal175 accounting).
Focused Second attempt2, SecondDone, Body, and Width24 builds passed (exit 0).
Ordered driver PID 527712: closure running.
closure: running.
full: not started.
check: not started.
Background PID 527712; current output /workspaces/kprog-raw/formal181/attempt3-closure.log.
Expected finish: closure within minutes; full build and make check duration not measured.
Exact next step: Read the current ordered-stage .rc and log; the driver starts full lake build only after closure passes, then make check only after full build passes. Migrate the next first failing obligation if a stage stops, or record all three passes.
Generated B 0; B comparisons 0; checker loads 0; timing runs 0.
Raw logs and ordered stage script: /workspaces/kprog-raw/formal181.
