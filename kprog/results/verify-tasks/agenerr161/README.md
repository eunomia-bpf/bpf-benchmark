Tracee post-xKDiTz: one index for bounded map-byte copies

Candidate production commits (not yet landed):
0294b898cb Retain arm64 copy and comparison interval prerequisites (restores 5de4185e9b).
f9a41f3f08 Preserve constant arm64 stack coordinates through immediate arithmetic (restores b34d05a420).
d4a1604848 Preserve one arm64 map-copy index across native byte operations (48 production lines, 97 test lines, two evidence rows).

The new map/map path resolves invariant addresses once and uses the same counter for each byte load and store. Its guard uses the existing pointer tags and default read-fault model. The original handler path remains for other tags and custom read-fault models. Forward order, overlapping buffers, default null reads, zero-length untouched byte/next registers, first-zero and equality exits, and NZCV are preserved. Differential native/iterator tests pass 10,560 cases; three stack-coordinate tests also pass. The rendered source contains 40 shared-index paths and 87 direct stack-coordinate operations. No timing or performance work was run.

Retained prior verdict: B at b34d05a420 refused at B48869 / native P0x4508 (add x10, x9, #0x10), after 16,777,217 processed instructions; max_states_per_insn=85, total_states=1,463,566, peak_states=33,473, stack=392+0 bytes. This stays next to B at f32a8cd8d1, refused at B41179 / P0x3780. The earlier rotating capture's hottest instructions B53075-B53077 had 321 visits around P0x4934-P0x496c, with map offsets 0..16383 and copy lengths 0 or 0..4094 (agenerr160/instruction-evidence.json).

The previous collector failed after recording and indexing its first verdict, while constructing the cleanup log path. Its load is not repeated. Server 1434915 was stopped and worktree agenerr160 was saved and dropped. The current collector uses an explicit parenthesized filename.

Scope: arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz only. Earlier acceptances keep their verdicts with zero generation or load. Current source/verification-tool commit: d4a1604848. Generation has its own 6 GiB virtual-memory limit; the Spark guest has 16 GiB outside that limit. Generation and all raw output live under /workspaces/kprog-raw/agenerr161/; compiler intermediates are under /var/tmp/kprog-tmp/agenerr161/. The pipeline uses bsame.py, then vindex claim, and loads only a changed B with a newly reserved claim, once. It indexes the result, lands on a named acceptance, otherwise saves and drops the worktree, stops the transfer server, and commits the completion receipt.

Counts before -> currently recorded after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1.

Stage: generation. Generator PID 1450219; transfer server PID 1450495; collector/dispatch PID 1451168. Generation began at 11:00:58Z; estimated generation/load completion about 11:15Z, based on the prior 697-second generation. The session ends under the no-wait rule.

NEXT: read pipeline-state.json, records.json and verdict-summary.txt after collector completion. The collector performs generation, bsame comparison, claim, one first load, indexing, worktree disposition, transfer-server cleanup, and the completion receipt. If pipeline-error, resume only its missing step; preserve existing claims and indexed verdicts. On refusal, map the new first instruction using the retained BTF and /var/tmp/kprog-tmp/agenerr161/candidate.c, then capture that B once for its dominant state and change the next live value. No external blocker is established.
