Four proof modules now follow the exported label14 width call, byte-copy body, copied-byte read and tag6 pointer branch. Their focused builds passed. The commits and build identities are recorded in result.md and the stage status files.

All 93 existing theorem names remain across the four modules. The proof diff is 25 lines added and 25 removed. Production changes are zero lines. Application proof inventory remains Cilium 571 modules and 4,798 theorem declarations; BCC, Katran, OTel, Tetragon and Tracee each have zero. Scoped O1/O2/O4 remains 4/1/1.

The dependent build and full make check first fail at ConfigByteDataTagLoop.lean:85:2. Full check also reports ConfigHalfFaultRun.lean:110:2. The exact next migration step is recorded in result.md.

Raw evidence is kept under /workspaces/kprog-raw/formal240/; completed build logs and statuses are archived here. No background job remains. This proof-only step generates and loads no bytecode.
