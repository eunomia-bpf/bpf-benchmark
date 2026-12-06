aframe134: completed arm64 packed-tag mask instruction selection

Request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY (Tracee).
Tracee named cohort: before 0 accepted / 1 refused; after 0 accepted / 1 refused. Other applications: zero generations and loads. Application totals remain with the coordinator census.

Production candidate c3553ab38683dfb328a77fff09b16fc93d55c50a — Keep arm64 completed tag masks as unsigned backend arithmetic (saved and dropped).
Verification-code commit: c3553ab38683dfb328a77fff09b16fc93d55c50a.
Restored saved chain 5fb93da3b0. The actual rendered source includes the task-worktree header. Preprocessing expands 24 runtime mask expressions and 24 completed barriers at each of P0x3318 and P0x332c; the prior identical-B result therefore does not come from a missing header or substitution.
The candidate emits the final unsigned shift and decrement together. For x=0, x|-x is zero and the result is UINT64_MAX; for x!=0, either x or -x has bit 63 set and the result is zero. The focused B compile has six instructions, no conditional branch, and the required logical shift and decrement. The native store order and tag values stay as before.

Candidate verdict: refused.
Full-request unoptimized frontend: 4,180 completed-mask arithmetic sequences. Full B: the five named P0x3318 signed-mask branches and one P0x332c branch are absent. This records where the earlier completed-mask source barriers lost the required arithmetic form during later lowering.
B at 1a379a3ce081b0a13fb99e560e83b1e1b8ab7971 keeps its retained refusal (16,777,217 processed instructions; frame 440 bytes; B14381 / P0x21d0).
New B at c3553ab38683dfb328a77fff09b16fc93d55c50a is refused: 16,777,217 processed instructions; frame 440 bytes; stop B24753 / P0x3314. One generation and one indexed first load. Key e2ce8eaf7423970ea49aa424a3254d9f136ed46db35b4f80648fdee1eb66798f.
Validated full-request BTF source records: 3411.
P0x3318: 203 mapped instructions; 0 signed > -1 branches; 12 unsigned shifts by 63. Retained B had five named signed-mask branches at P0x3318 and one at P0x332c.
P0x332c: 149 mapped instructions; 0 signed > -1 branches; 6 unsigned shifts by 63. Retained B had five named signed-mask branches at P0x3318 and one at P0x332c.

Stages: {"bsame.txt": "different: rel .relkprobe/trusted sec kprobe/trusted", "claim.rc": "1", "generation.rc": "0", "load-next.rc": "0", "postprocess.done": "indexed; worktree action recorded", "worktree-drop.rc": "0", "worktree-land.rc": "pending"}.
Background jobs: {"generation": {"alive": false, "pid": "261449"}, "load-server": {"alive": false, "pid": "266897"}, "pipeline": {"alive": false, "pid": "266874"}}.
Spark first-load driver PID: 1809879 on spark1; output /home/yunwei37/kprog-verify/aframe134-load/diagnostic. Relay request aframe134-1 completed. Workspace upload server PID 266897, port 19734.
Completed outputs: /workspaces/kprog-raw/aframe134/generation.rc, bytecode-evidence.json, claim.json, result/, index-add.json and postprocess.done. Saved candidate: /workspaces/kprog-raw/worktrees-saved/kprog-aframe134-20261206T015504Z. All jobs have exited; the owned upload server child PID 266898 was stopped.

Exact next step: Use the retained c3553ab386 B for one permitted processing-limit state diagnostic using agenerr21. Source-map B24753 / P0x3314 and the measured repeated states, then choose the next lowering change from that evidence. Keep the indexed refusal and do not repeat an ordinary verifier load.
Blocker: the named request has no landed acceptance at this receipt.
Raw evidence: /workspaces/kprog-raw/aframe134. Compiler records and compressed generated source are retained there; scratch compiler products were removed after the step (cleanup.json). No timing or performance work.
