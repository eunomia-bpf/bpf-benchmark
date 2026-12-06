# xframe97: byte allocation and frame measurement

Request post-0s9h2j at 0731db10d6 measured a 704-byte frame and 704-byte rounded chain. Its 117 declared objects occupy 579 bytes: 66 eight-byte words and 51 byte cells. Frame padding occupies 125 bytes. The allocator handled only word objects. The measured word peak is 62 cells at bb10518:7; instruction-evidence.json retains that block and all peak cell identities. The retained packed block includes LDD cell244 followed by LDD cell253 at this point.

Candidate 428203e1e8 includes byte objects in initialized-lifetime and interference analysis. A byte conflicts with both halves of a live word, so its accesses keep complete-word spill metadata separate. Disjoint byte lifetimes may reuse an offset; simultaneous bytes occupy separate offsets. Word allocation compares degree and saturation orderings and keeps the smaller coloring. Design sentence: 用 eBPF C 写一个目标 ISA 的忠实解释器.

The diagnostic applies the candidate allocator to the retained 0731db10d6 packed MIR. It measures frame528 B and rounded chain544 B. This is a separate compiler-layout diagnostic, without a checker load. All 51 byte objects receive shared storage. A complete lowering measurement from the retained original MIR runs separately at 428203e1e8.

Candidate 63619bdff6 updates all frame references in memory annotations and removes annotations whose access moves within a shared object. The running measurement imported the preceding 428203e1e8 implementation. Commit 2906ba3ba7 records removal of 1005285686 bytes of consumed compiler products; raw measurements, evidence and logs remain.

Validation: 142 focused checks pass (94 frame checks, 48 comparison checks). The frame set includes 13 new byte-allocation checks, with differential execution of 32 mixed-storage sequences over five scalar roots. Coverage includes live upper halves, live word metadata, overlapping bytes, loop-carried bytes, missing definitions, memory annotations, address-taking and observable stores. Six before/after unit inputs emit through LLVM. These unit inputs received zero checker loads.

| Application | Named before | Named after | Application before | Application after |
| --- | --- | --- | --- | --- |
| Tetragon | 0/33 | 0/33 | 68/116 | 68/116 |
| Tracee | 0/19 | 0/19 | 132/165 | 132/165 |

Counts carry the task brief's retained verdicts. New request generations, bsame comparisons, index claims, loads, verdicts and landings: 0/0/0/0/0/0. The completed frame measurements remain above512 B.

The complete measurement started 2026-12-06 07:22:07 UTC: launcher678058, generation678062; expected finish about07:39 UTC, based on the preceding1009-second measurement. It uses CPUs8-19 and a6GB generation limit. Outputs: /workspaces/kprog-raw/xframe97/{measure.exit,measurement.json,normalizations.json,peak.json,stages.json,plan-evidence.json,layout.log,measure.log}. Worktree: /var/tmp/kprog-worktrees/kprog-xframe95; wt.sh task name xframe95. Worktree HEAD2906ba3ba7, with production63619bdff6 and428203e1e8. Reaper threshold09:17:52 UTC; land or preserve/drop before then.

Exact next step: after PID678062 exits, read measure.exit, measurement.json, peak.json and byte_frame_lifetimes in normalizations.json. If rounded_chain<=512 B, generate post-0s9h2j using the current worktree's gen.py and /workspaces/kprog-raw/xframe90/requests.tsv under6GB. Compare against its latest retained B with bsame.py. A same result retains its verdict. For a different B, use vindex claim: reserved(exit1) permits one load and add; retained(exit0) and busy(exit3) stop before loading. Guest loads run outside the generation memory limit. Continue with only the named52 requests lacking retained acceptance, then wt.sh land xframe95 when the named requests gain. If rounded_chain>512 B, inspect the new word/byte peak and reaching definitions to reduce the remaining word lifetimes before generating B. The diagnostic still allocates66 words; its rounded chain544 B is the current completed limit observation. Keep each verdict with its B and generating commit.

Blocker: the complete candidate measurement is running; the completed diagnostic rounded chain544 B exceeds512 B.
