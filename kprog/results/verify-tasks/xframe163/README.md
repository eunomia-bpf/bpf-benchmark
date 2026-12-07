xframe164 continuation of xframe163: native RDI lifetime lowering

Saved task-worktree commits:
8f588a99b1 Recover retained lowering for native value origin analysis.
f57e623443 Retire unread native RDI values at proven control-flow joins.
ff1588f7e2 Distinguish external call relocations in native RDI liveness.
No production change has landed.

Selected fp-264: 21 identity-independent forms at retained B329161,
versus R5 4, fp-280 2, fp-296 4 and fp-416 2.
Retained generating commit 30582e4bc4; refusal 16,777,217 processed,
terminal B329015; frame 472 B, rounded chain 480 B.
Retained B329160/B329161 visits: 142,282 each. No after count yet.
The predecessor's regenerated B is the same by bsame.py, with no reload.

The selected source channel is native RDI. The native definitions and
first uses are recorded in rdi-native-evidence.json. The former analysis
reported an input read at P0x406; that relocation is the argument-free
bpf_get_current_pid_tgid helper, which clobbers caller-saved RDI under
the existing helper contract. From the epilogue, the refined traversal
finds zero incoming-RDI reads and five complete overwrites. Unknown calls
keep their inputs live; internal returns reach every recorded caller;
outer outputs, partial writes and unresolved transfers remain conservative.
The lowering clears only unread incoming RDI at proven native joins,
including P0x1574, before the P0x1577/0x157b/0x1585 return sequence.
It follows design step 2, specialization of faithful instruction handlers.
Eight focused tests passed. The final relocation fix keeps the rendered
representative source identical to f57e623443 (render-equality.json).

Counts before -> after (supplied snapshot; no new census):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.

Background pipeline PID 949655, started 2026-12-07 around 02:34Z;
generation expected around 02:45Z, first load follows if layout permits.
Raw directory: /workspaces/kprog-raw/xframe163/rdi/.
The generation process alone has the 6 GB limit; the guest is outside it.
The pipeline compares with the retained predecessor B using bsame.py,
stops on same or retained/busy claims, loads a reserved changed B once,
adds its verdict to vindex and summarizes its log with vlog.py.
Generation uses the f57e623443 snapshot; final rendered-source equality
is recorded separately and does not substitute for a bytecode comparison.

Exact next step: read rdi/generation.exit, rdi/load.exit and rdi/load.json.
If the new B is accepted, keep its generating-source attribution at
f57e623443 and its verdict without regeneration or reload. The final
relocation fix has identical rendered source for this representative.
Land the named gain using wt.sh land xframe163, then update this receipt
and clean scratch.
If refused at the processing limit, perform the permitted single diagnostic
for this B to count visits at the new instruction corresponding to retained
B329160; use the xframe161 capture driver and update paths to rdi/gen.
Record the measured branch visits and the exact next native channel.
If generation or layout fails, retain its evidence and fix that stage.
Worktree /var/tmp/kprog-worktrees/kprog-xframe163 remains for the running
pipeline; created 02:06Z, expires 05:06Z. Land or save/drop before expiry.
No other task-started background job remains.
