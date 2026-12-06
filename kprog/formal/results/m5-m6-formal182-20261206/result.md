Proof-only migration of label24 call, operand, result, write and composition temporaries.
bc2debf0fc2f44f32081825eec3ce03375609d6d Migrate label24 register-reader temporary proofs
8c00c91373399aae7638d424ea249885a0df6ad5 Migrate label24 operand-selection temporary proofs
565b5dee4fe7badec6c03182657b026acb5e76e4 Migrate label24 result-path and gate temporary proofs
c2b498340927332dafacc2687f7c1544e6f1b8c0 Migrate label24 pointer-write temporary proofs
e0688158de44ed5bf19da84e820d59dee3c7653e Migrate label24 instruction-composition temporary proofs
All 36 theorem names preserved; production changes 0.
Application module/theorem counts before -> after and after each proof commit: Cilium 571/4787 -> 571/4787; BCC, Katran, OTel, Tetragon, Tracee each 0/0 -> 0/0.
Scoped O1/O2/O4 4/1/1 -> 4/1/1 (retained formal175 accounting).
focused-addcalls: exit 1.
focused-addcalls-attempt2: exit 0.
focused-addlink: exit 0.
focused-addoperands: exit 0.
focused-addresult: exit 0.
focused-addwrite: exit 0.
closure: running.
full: not started.
check: not started.
Background driver PID 538846; current output /workspaces/kprog-raw/formal182/attempt1-closure.log.
Expected finish: closure within minutes; full build and make check duration not measured.
Exact next step: Read ordered-stage .rc files and log; the driver starts full lake build after closure passes, then make check after full build passes. Migrate the next first failing obligation, or record all three passes.
Generated B 0; B comparisons 0; checker loads 0; timing runs 0.
Raw evidence: /workspaces/kprog-raw/formal182.
