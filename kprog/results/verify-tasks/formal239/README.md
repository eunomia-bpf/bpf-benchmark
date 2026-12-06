GOT pointer temporary proof migration

The exported label10 reader returns into `_t'625`, and its writer reads the same temporary. The GOT Source proof now uses this identifier in its continuation, result environment, reader and writer forms, and writer expression-list proof. All 25 existing theorem names remain. Production code and exported Clight are unchanged.

The preceding dependent build exited 1 at Arm64CiliumCallerGOTSource.lean:126:96 and :129:111. Its status and first-error summary are retained here. Current build evidence lives under /workspaces/kprog-raw/formal239/.

The application proof inventory remains Cilium 571 modules and 4,798 theorem declarations; BCC, Katran, OTel, Tetragon and Tracee each have zero. Scoped O1/O2/O4 counts remain 4/1/1. This proof-only task generates and loads no bytecode.
