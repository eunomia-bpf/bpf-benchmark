# arm64 Tracee state-distribution capture

Named request: post-TNNfTY. Tracee accepted before 0/1 and after 0/1; refused before 1/1 and after 1/1. Other applications are outside this cohort. Zero generations and zero new verdict loads. The refusal of B at d5248c9b2cd6a9b97b98f3cd6fb48a6e6386929a remains indexed: 16,777,217 processed instructions at B19492, stack 464 B.

The saved 17-commit aframe88 chain was restored at shared base 9132393cef in the aframe89 worktree, reaching cfa079fbb0. No production edit was made. The restored chain was saved by wt.sh drop; drop.log records its exact saved directory. No production change landed.

One diagnostic capture of the retained B started on Spark1 using agenerr21 diagnose.py/state_log.c, adapted only for this request, existing aframe88 input paths and this task's output paths. It uses the same kernel Image, verify-b and verify-guest.py from the retained aframe88 guest bundle. Diagnostic logging uses level 6 and the 1,073,741,823-byte rotating buffer. The original indexed verdict is unchanged. Logs larger than 100 MB are gzip-compressed before archive transfer.

Both Workspace and Spark copies of B have SHA256 61e7ab86801e5195c8f87a674c4f8ef9aaf92644514e1c94e52ac2be1fc4e187. BTF source text matches regenerated source lines at B19361 (line 72862, P 0x2f0c) and B19492 (line 72879, P 0x2f10, ldr x10, [x8, x9]). Mapping validation is in mapping-check.json. This source rendering performs no B generation or load.

Pending at handoff: Spark1 driver PID 1685181, guest Docker client PID 1685187, under /home/yunwei37/kprog-verify/aframe89/. Workspace transfer server PID 1027828 and postprocessor PID 1028958. Expected capture and gzip/upload completion approximately 2026-12-05 16:00 UTC; this is an estimate. The capture had not returned at 15:49:20 UTC. Only waiting remained, so the session records these jobs without waiting.

Workspace raw root: /workspaces/kprog-raw/aframe89/. Expected archive: aframe89-diagnostic-result.tar.gz; analysis-summary.json, histogram.json, source-map.json and analysis.done are produced automatically by postprocess.py after upload. The postprocessor stops the transfer server after successful analysis. Scripts and logs are in this root; the full generated source is /var/tmp/kprog-tmp/aframe89/post-TNNfTY.c. No claim was created or modified by this diagnostic capture.

Exact next step: read analysis-summary.json and histogram.json once analysis.done exists. Name the busiest B instructions, varying registers/stack slots and their P mapping; inspect only those state slices. Restore the saved aframe89 chain in a new task worktree. Reduce that measured counter/cursor state expansion while preserving P semantics and the 512 B call-chain bound. Generate only post-TNNfTY using the worktree gen.py, with a 6 GB limit on generation only. Compare against /workspaces/kprog-raw/aframe88/gen-slot/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY/trusted_arm64.bpf.o using bsame.py. A different B requires vindex claim before its single first load and vindex add afterward. Land when the named request gains acceptance; otherwise retain its new verdict and exact continuation.

Blocker: the diagnostic state distribution is pending. No infrastructure error was observed at handoff.
