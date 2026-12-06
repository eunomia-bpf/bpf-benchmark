# xframe135 result

B at a307b24f61 for post-0s9h2j is refused at the processing limit.
The completed xframe134 pipeline compared different B with bsame.py, claimed
reserved, loaded once and durably indexed the refusal. Its load used verify
commit 42fcceacadeccb063f960d8a1beeaca6b036c403. This session ran vlog.py and a
read-only index lookup; matching_loads is 1. No repeated claim or ordinary load.

First refusal B69701 maps exactly through DWARF line 5569, column 2 and matching
BTF text to P0x1563 CALL bpf_map_lookup_elem. It processed 16,777,217 instructions
at limit 16,777,216. Frames are 464+0 bytes, rounded call chain 480 bytes;
444,719 instruction slots. The recorded terminal statistics are 81 maximum
states per instruction, 859,729 total states and 917,581 peak states. The first
refusal reports the processing limit at that call, with no type or interval
error reported there. The mapping recovers 15,843 exact DWARF source records.
The earlier B at 59c0f1c9bb keeps its refusal and rounded 512-byte chain.

Recovered candidate e51c40754c — Specialize proved epilogue transfers and frame
retirement together — restores a307b24f61 on current master. No new production
lowering was added: the new first-refusal site alone does not measure where
state visits are concentrated. Both xframe134 and xframe135 worktrees were
saved and dropped; no candidate landed. Their source commits remain in the
shared object store and patches under /workspaces/kprog-raw/worktrees-saved/.

Counts before -> after (supplied application counts; no new census):
Tetragon named 0/33 -> 0/33, application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19, application 132/165 -> 132/165.

One instruction-visit diagnostic of the retained candidate B started at
2026-12-06T19:00:39Z, PID 249445, CPUs 12-15, 16G guest. It is diagnostic evidence
next to the indexed refusal, not a new indexed verdict. Expected completion
about 19:10Z, depending on full-state capture. Outputs are
/workspaces/kprog-raw/xframe135/diagnostic/{exit,visits.tsv,full-state.log.gz,verdicts}.
No generation process or task worktree is needed by this diagnostic.

Exact next step: after diagnostic/exit exists, summarize its checker log with
coordinator/tools/vlog.py. Run diagnostic/analyze.py once with stdout saved to
analyze.log, preserve any analysis failure and correct only the analysis.
Compare its terminal processed count and frame with the retained ordinary log.
The analyzer already references this B and the exact source mapping. Group
visits by exact P instruction and generated operation before choosing the next
semantics-preserving lowering change. Restore e51c40754c in a new task worktree
on current master for that measured change; generate only still-refused named
requests, compare with bsame.py, claim changed B and load reserved B once.
Land only a named gain. If the diagnostic remains active, end the session and
start the continuation after the outputs exist. Its run.sh compresses the full
state log after the guest finishes.

Publishing blocker: existing master history contains the 175.86 MB
kprog/results/verify-tasks/atetframe206/instruction-evidence.json; the remote
rejects that history at its 100 MB file limit. Local receipt commits remain.
