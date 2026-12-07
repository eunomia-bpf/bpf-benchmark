aframe309: candidate 047d21e4fb committed; generation and bounded follow-through running.

Production: preserve proven non-coordinate sources at native stack stores. The existing native must-nonstack and non-return facts omit coordinate conversion for these stores while retaining native value bits, tag and flags. This follows design.md pipeline step 2 and lines 327-328 on ordinary operations with static type tracking. The candidate restores the retained measured region lowering from 65d9090bd8. It has not landed.

Checks: Python syntax checks passed. Focused source-fact checks select only aliases=False and ghost=False; stack, return and unknown facts retain existing lowering. The generated source includes the proof-directed selector at P+0x90.

Prior first verdict read once with vlog.py: B at 65d9090bd8 refused at B1993 / P+0x90 after 1031 processed instructions, frames 480/16 B, rounded chain 512 B. The instruction adds an unbounded coordinate to the event_data_map value pointer after a dynamic tag read. B at 7049ffee62 remains refused at B144708 / P+0x5d40 after 5120 processed instructions.

Counts before -> current: BCC 23/23 -> 23/23; Cilium 28/28 -> 28/28; Katran 1/1 -> 1/1; OTel 6/13 -> 6/13; Tetragon 66/115 -> 66/115; Tracee 140/169 -> 140/169; arm64 264/349 -> 264/349; post-HZ4h1r 0/1 -> 0/1.

Generation PID 1546756, expected finish by 2026-12-07T13:07Z. Follow-through PID 1547642, expected finish by 2026-12-07T13:27Z. Logs and output are /workspaces/kprog-raw/aframe309/. The follow-through measures frames, compares against aframe308 with bsame.py, honors vindex claim states, loads a changed within-limit B once on Spark, records its first refusal mapping or lands an acceptance, and commits the final receipt. Above-limit chains stay unloaded. Only generation receives the 6 GB limit.

Exact next step: Read completion.json and final-receipt-commit.log after followthrough exits. If incomplete, finish only the missing frame/compare/claim/load or landing step. Do not repeat any claimed or indexed load.
Blocker: generation is running; no new verdict exists yet. Worktree TTL ends before 2026-12-07T15:39Z.
