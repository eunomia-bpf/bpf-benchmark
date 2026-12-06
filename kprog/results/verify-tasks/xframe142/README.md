# xframe142 result

Candidate 5f7e05f834bf055269a88b21aa86a23abc830146 — Normalize POP byte tags with bounded arithmetic across epilogues.
The saved 246ccd400a lowering chain was recovered on current master. The joint
change applies to every POP expansion: for a byte-sized saved tag, the nonzero
bit of tag XOR SPILLED_SCALAR is ((delta + 255) >> 8). This preserves all 256
tag cases, pointer selection, raw/metadata reads, SP updates and retirement.
All 222 recovered-chain tests pass, including 9,216 differential POP cases
with undefined-behavior instrumentation. Change lines including recovery:
production +2,079/-72, tests +3,175/-0, freeze records +21/-0.
Candidate has not landed.

The xframe141 diagnostic completed at 2026-12-06T20:30:44Z with both exit codes 0.
Its full-run counters sum to all 16,777,217 processed visits across 19,989 visited
B indices, including state-cache pruning and the final processing-limit increment.
There are zero probe read failures and zero out-of-range indices. Its 524,288-slot
counter array covers the 440,931-slot B. Auxiliary entries B0/B1 contribute four
extra probe entries, removed from the process-counter total. The source-text POP
group accounts for 8,755,586 visits (52.19% of all processed visits).
The retained B at 246ccd400a remains refused, first refusal B431616; frames
456+0 bytes, rounded chain 480 bytes. vlog.py summarized the completed log.
No ordinary load or claim of that retained B was repeated.

Leading BTF source-text groups (visits; representative B):
- 2,456,156; B6176, empty/line-zero source record.
- 1,226,229; B432572, deferred-stack POP RBP.
- 1,151,003; B432414, deferred-stack POP RBX.
- 1,090,047; B432522, deferred-stack POP R15.
- 909,580; B432448, deferred-stack POP R13.
- 702,580; B432180, map lookup helper call.
- 682,185; B432438, deferred-stack POP R12.
- 639,744; B432405, deferred-stack POP RBX, exact P0x157b record.
- 562,804; B432287, map lookup helper call.
- 499,639; B432511, deferred-stack POP R14.
Repeated epilogue source-line numbers do not establish an exact native address
for every group. diagnostic-summary.json retains source text and counters;
profile-groups.json and full per-B counters remain in persistent raw output.

Counts before -> after (supplied application counts; no new census):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.
Each verdict stays with its B and generating commit.

Pipeline PID 339223, started 2026-12-06T20:39:33Z; expected
finish about 2026-12-06T20:48Z. Driver: /workspaces/kprog-raw/xframe142/pipeline.sh.
Outputs: /workspaces/kprog-raw/xframe142/{generation.exit,gen,bsame.log,
claim.log,candidate-layout.json,load.json,verdicts,load.exit,pipeline.finished}.
Generation uses CPUs 16-19 and a 6 GiB process limit; its conditional first load
uses CPUs 12-15 and a 16 GiB guest outside that limit. Before loading, the driver
compares against xframe140's retained B with bsame.py; same retains its verdict.
Claim exit 0 retained and 3 busy skip loading, 1 reserved permits one load, and
2 records an input/index error. Actual verdicts are added to the shared index.
The driver checks the generated rounded frame chain is <=512 bytes and .text
has at most one helper. No new candidate frame or acceptance is claimed yet.
Worktree: /var/tmp/kprog-worktrees/kprog-xframe142; created about 20:32Z, TTL ends about 23:32Z.

Exact next step: once pipeline.finished exists, inspect generation.exit and
load.json and summarize each new checker log with coordinator/tools/vlog.py.
Do not repeat any completed claim or load. On a named gain, land xframe142 with
wt.sh land and generate the other still-refused named requests from the recovered
52-request list. On refusal, map the first refusal from this candidate's BTF
records, record the measured cause, and save/drop xframe142. Remove its compiler
intermediates when the step that uses them ends. If generation is incomplete,
finish only the missing step. The only remaining input is the running pipeline;
this session ends under the no-waiting rule.
