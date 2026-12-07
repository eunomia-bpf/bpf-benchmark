atetframe304: measured branch resumptions and signed SUBS candidate

Retained post-JJoagQ B at 4a96fb14c5 remains refused: jump-sequence limit at B54697 / P0x1b3c, 2,942,453 processed instructions, 65,537 jumps, 73,772 instructions, frame 416 bytes. analysis.rc=0. No repeated load or diagnostic of that B was performed.

The captured branch evidence is recorded in branch-analysis.md and branch-evidence.json. B8061 / P0x1a54 and B8150 / P0x1aa4 each resume 2,056 times in the rotating capture. B8014 and B7999 / P0x1760 resume 1,186 and 1,182 times. Counts measure captured resumptions, not peak pending depth. fp-280 carries differing live pointer offsets; fp-344 carries differing scalar bands. Native instructions read these values after the join.

Candidate 51466d1844 extends the existing adjacent SUBS lowering to signed B.LE, testing captured operands before writeback while preserving the modulo-word result and NZCV. It retains independently reachable branch entries. Three focused tests pass. A host harness checked the existing comparison/writeback macro with reference flags over 64 boundary operand pairs in three destination positions and 10,000 deterministic pairs; exit status 0.

Restored candidate chain on current master, currently unlanded:
51466d1844 Fuse signed SUBS and LE branch using captured native operands
3ff3494bcd End private spill lifetimes on branch entries bypassing final reads
40d6fe1409 Preserve mixed-width private spill reads with byte liveness
fb5762d78f Recognize word stores and normalize dead private spill values
46fa9e66c7 End disjoint private word spill lifetimes after final reads
69814e811b Include saved specialization dependencies and comparison tests
bb7eaefa98 Compute native lookup zero flags before helper release

Counts before -> after per named application: BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0. New candidate verdict is pending; totals remain with the census.

Generation PID 1409138 writes /workspaces/kprog-raw/atetframe304/generate.rc and gen/ for post-JJoagQ only, under the per-generation 6 GiB limit. Background finish.py PID 1410356 continues after generation: compare against retained 4a96fb14c5 B with bsame.py, claim once, and only for a different B with reserved claim submit Spark relay atetframe304-1 and collect/index its single 16 GiB guest load. Retained and busy claims stop before loading. The driver refreshes the pod address when submitting. All phase logs and outputs remain under /workspaces/kprog-raw/atetframe304/. Expected finish: about 5–15 minutes after this handoff, subject to generation and relay completion.

Exact next step: read finish-status.json. On accepted, inspect load-results.json and land with wt.sh land atetframe304. On refused, record the first refusal instruction and processed count with vlog.py, save/drop with wt.sh drop atetframe304, and commit the result receipt. On same/retained/busy, preserve the printed verdict or claim without a load and save/drop the candidate. On error, inspect the phase logs and finish only the missing step, preserving any existing claim and indexed verdict. Record the landed or saved candidate hash and the verification commit from atetframe304-001-identity.json. No candidate has landed in this session.

Worktree remains at /var/tmp/kprog-worktrees/kprog-atetframe304 while generation uses it. Its three-hour TTL ends at 2026-12-07T13:07:59.422147+00:00. Stop at the measured-cause handoff because only background generation/load completion remains. Landing blocker: the candidate has no verdict yet.
