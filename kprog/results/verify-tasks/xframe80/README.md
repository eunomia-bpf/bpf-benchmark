# xframe80 private-frame allocation

Production candidates (unlanded):
- a5f5b5b00b Remove unobserved private frame stores before coloring.
- 701b4ef19d Preserve observable private stores during frame allocation.
50 focused tests pass (18 allocation, 10 frame, 14 comparison, 8 packed-half).
Packed input: 99 eligible cells / 792 B; 98-cell clique / 784 B; excluded cell0 / 8 B. Observed reads missing definitions: 0.
Cell246: 1029 reads / 0 missing; cell264: 416 reads / 0 missing.
Measured liveness: 95 cells at bb195123 index170, LDD cell308; instruction-evidence.json lists the live cells.
a5f5b5b00b: 256 stores removed; 1 cell reused; frame800 ->792 B, rounded chain800 ->800 B.
701b4ef19d: 0 stores removed; 1 cell reused; frame792 B, rounded chain800 B.
701b4ef19d packed MIR exactly matches the retained xframe79 reused packed MIR (SHA256 in guarded-mir-comparison.json). Full executable bsame remains pending with the running generation; no new B verdict was requested.
Tetragon named0/33 ->0/33; application68/116 ->68/116.
Tracee named0/19 ->0/19; application132/165 ->132/165.
Claims/loads/new verdicts/landings: 0/0/0/0.
Full generation at a9707fb881 is running; bsame comparison and full-program frame remain pending. No checker load qualifies yet.
Task worktree xframe79: /var/tmp/kprog-worktrees/kprog-xframe79; expiry2026-12-06T04:50:10Z. Keep it for the active predecessor generation, then save/drop if the named requests have no gain.
Active PID266637: predecessor full generation; expected finish timeout boundary 2026-12-06T03:54:08Z; successful finish unestablished; output /workspaces/kprog-raw/xframe79/measurement.json.
Exact next: consume the completed xframe79 generation/bsame/rounded-chain report. Claim/load a changed executable once only if its rounded chain<=512; land on a named acceptance gain. Otherwise inspect the 95-cell live set at bb195123 index170 for reconstructible frame values; all 256 no-read stores are observable. Preserve/drop xframe79 before its 04:50:10Z TTL after its generator exits.
Blocker: measured rounded chain800 B; full generation and comparison are pending.

The packed diagnostic starts from the retained post-0s9h2j compiler intermediate. It measures allocation rather than a full-program checker verdict. Every candidate retains its own evidence. Volatile and atomic stores remain observable in 701b4ef19d.

Design conformance follows the faithful interpreter and ordinary stock-checker analysis in kprog/docs/design.md. Benchmark settings, native P, checker code, performance results and paper files are unchanged.
