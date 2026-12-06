XDP reader-tag and MOV/STP prefix proof migration

The reader source-choice proof unfolds exported memory-read statement 30. The MOV/STP prefix binds its successor to exported statement 623. Their theorem statements, transition counts and all 47 theorem names remain unchanged. Focused builds passed for XDPReaderTag, MOVSTPPrefix and MOVSTPGuards.

The full check at bb85f7490b5e9490d3f5c3db5f5dc5304948dd56 exited 2. Its first obligation is error: KProgFormal/ClightRefinement/Arm64CiliumCallerMOVSTPAlignment.lean:46:36: Unknown identifier `_t'14509`. The remaining diagnostics are retained in check-status.json; result.md names the exact continuation.

Proof edits total 2 added and 2 removed lines across two modules. Production code edits total zero lines. The proof inventory remains Cilium 571 modules / 4793 theorems and scoped O1/O2/O4 4/1/1.
