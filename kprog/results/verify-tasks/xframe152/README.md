# xframe152 result

The R14 type join is traced to the eight-cell 32-bit saved-tag storage
change 5826641970, rather than the binding-width correction 07df671165.
Native 0x33 copies the process_call_heap map value into R14. The callee
at native 0x24fc saves R14; native POP 0x257b restores it.
B67389 stores low tag nibble 6 with a 32-bit stack write at fp-12.
B145342 reloads that word with interval 0..4294967295; the nibble fact
has been lost. POP refines the nibble to 1..9 and its scalar-tag
normalization widens the abstract interval to 1..256. B145352 restores
the separately spilled map-backed value from fp-128. B145360-B145361
spill the resulting R14 pair to fp-288/fp-280. B450-B451 reload it;
the later STACK arm at generated line 836 ends at refusal B332633.
The retained B at 07df671165 stays refused: 24,784 processed, frame 448 B.
This analysis establishes loss of checker facts; it establishes no
source semantic violation. Structured instruction evidence is retained.

Candidate commits in task worktree:
- b46335d7a1: recover 69a71c50c5, 5826641970 and 07df671165 on current master.
- d630d8db68: keep eight-cell groups with 64-bit saved-tag backing words.
- 49205e0182: check complete eight-byte BPF stack accesses for packed tags.
The candidate changes storage width and preserves native values, tag
updates and stack lifetimes. All 226 focused tests pass. The new spill
regression is included. A separate observed encoding issue is recorded:
SPILLED_U32=20 is truncated to 4 by four-bit storage; the observed R14
save uses tag 6, so this is not its measured cause and is unchanged here.

Counts before -> after (supplied application snapshot; no new census):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.
No new checker claim or load has occurred; no production landing yet.
Verification code for the retained load: 42fcceacadeccb063f960d8a1beeaca6b036c403.

Generation is running: shell PID 598025, gen.py PID 598028, service PID
598061. It started near 23:17:36Z on 2026-12-06; expected finish near
23:24Z, using the preceding generation's 373-second duration as estimate.
Output: /workspaces/kprog-raw/xframe152/generation.exit and generation.finished;
B: /workspaces/kprog-raw/xframe152/gen/
x86_kvm_corpus_20261201_164031_677736-post-0s9h2j/trusted_x86.bpf.o.
The task worktree /var/tmp/kprog-worktrees/kprog-xframe152 stays available
for this active generation and must be landed or saved/dropped before
its three-hour deadline near 2026-12-07T02:12Z. No idle session is retained.

Exact next step: when generation.finished exists, inspect gen.json and run
/workspaces/kprog-raw/xframe152/load.py once in a detached background job
outside the generation memory limit. It compares against the retained B
at 07df671165 with bsame.py, checks the 512-byte frame/call-chain layout,
then claims the changed B, loads only a reserved claim once and records
the indexed verdict. Retained or busy claims stop before loading.
Summarize its log with coordinator/tools/vlog.py. On a named gain land
with wt.sh land xframe152; otherwise record the new verdict and save/drop
the candidate. Preserve every earlier verdict. The pending generation
and its first changed-B verdict are the remaining steps before landing.
