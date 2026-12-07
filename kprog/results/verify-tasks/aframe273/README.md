aframe273: the fixed extraction-count stop is measured and corrected in candidate fda20b19f8. Generation is active; no landing or new checker verdict.

At b59cee7895, post-5VMIVk completed all 47 frontend regions, LLVM linking and inlining, then optimizer-region --auto 900000 returned 6 after exactly 128 successful extractions. The caller fell from 3263329 to 2660746 IR instructions; the final extraction removed 4707 caller instructions and produced a 4716-instruction helper. The 97 recorded frontend stages peak at 2807904 KiB; the prior region pass did not record its own RSS. selection-stop.json preserves the stage evidence. No old B was regenerated or loaded.

Candidate fda20b19f8 replaces the fixed 128-step stop with strict decrease of total instructions above the per-function allowance, counting newly extracted helpers. LLVM extraction, ordinary capture boundaries and the existing partial-module stop remain. Design sentence: kprog/docs/design.md, “把目标程序切成更小的、对 verifier 可处理的 region,并在它们之间 emit 边界 materialization。” Freeze-open rows name the measured evidence. New change: production +16/-3, focused semantic fixture +57/-1, freeze records +2. The predecessor candidate chain is restored in the task worktree.

Validation: the old compiler stops after 128 extractions on the focused fixture (remaining caller 7970). The changed compiler completes 149, with maximum function size 4001 under allowance 4096. All 65536 executions agree before/after at O0/O2 (checksum 7933072656734873216). The non-progress fixture stops after one extraction, exit 6, and its partial LLVM module verifies. The existing suite passes 82 semantic/storage fixtures. Raw test logs, including the first fixture configuration, remain under /workspaces/kprog-raw/aframe273.

Counts before -> after (inherited census, no new request verdict): bcc 23/23 -> 23/23; cilium 28/28 -> 28/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; tracee 140/169 -> 140/169; total arm64 264/349 -> 264/349. Named post-5VMIVk 0/1 -> 0/1. The exact-request index has zero entries before generation.

Active job: generation driver PID 887108, started before 2026-12-07T01:51:34.782289+00:00, candidate HEAD fda20b19f8. Worktree /var/tmp/kprog-worktrees/kprog-aframe273; TTL ends 2026-12-07T04:47:25.640005+00:00. Source and patch commits are durable in the object store and /workspaces/kprog-raw/aframe273/candidates/. Command /workspaces/kprog-raw/aframe273/generate.sh uses the task gen.py, one worker on CPUs 8-19 and a 6291456 KiB address-space limit inherited by generation processes only. Output /workspaces/kprog-raw/aframe273/generated-current/arm64_qemu_corpus_19700101_000002_713901-post-5VMIVk/; driver log generation-driver-2.log, stage measurements region-measurements.jsonl, whole-generation usage generation-resource.json. Expected finish approximately 02:26Z; the next selector stage may take longer than the preceding 128-extraction run. The per-request timeout is 7200 seconds.

Exact next step: after PID 887108 exits, read the existing gen.json and region-measurements.jsonl once, without another generation. If complete, run /workspaces/kprog-raw/aframe273/prepare-load.py; it measures rounded direct-call chains (<=512 B), confirms temporary frontend helpers are absent, compares through bsame.py, and claims once. Retained (0), same B, or busy (3) stops before loading. Reserved (1) alone permits package-load.py, server.py on port 20273, and load.py 1 through a fresh aframe273-<n>.sh relay request for spark1. Read hostname -I and update load.py if the current 10.42.1.20 address changes. The prepared guest load requests 16 GiB and recorded real inner-map shapes, outside the generation limit. Start it detached; collect its archive, register the actual verdict with vindex.py add, and summarize with vlog.py. Land aframe273 with wt.sh only on the named gain. If generation stops, record its stage, first diagnostic and measured memory, then address that stage. If rounded call chains exceed 512 B, record the frames and reduce toward the measured live peak. Keep every verdict with its B and generating commit. Save/drop the worktree if stopping without an active continuation, before TTL expiry.

Candidate commits (unlanded):
bcc5f9b75b Share scalar-store debug locations by source line
667c01b6c0 Check emitted BTF line record preservation
4c071fb28c Retain native boundary labels without frontend temporary names
76cc05010b Bound frontend expansion of stack write events
00e03d82d4 Partition native source before frontend macro expansion
6b9eebcc31 Retain canonical source state and remove frontend partition helpers
2477da508f Exercise source regions across cleanup scopes and typed section data
1a08485d66 Keep the entry section on the reassembled source definition
63aebc1262 Carry entry macro bindings into the first source region
fda20b19f8 Complete useful native-region extraction beyond a fixed step count

No bytecode object, frame report, bsame comparison, claim or guest load exists yet for this candidate. The outstanding step is generation, followed by frame review and the first load if permitted. No timing or paper work.

The first driver exited before starting generation because /usr/bin/time is absent. The active driver uses measure.py with wait4 resource accounting; the first log is retained as generation-driver.log. No request generation ran in that first driver.
