Tracee constant-extent candidate: refusal mapping and state capture

Named request: arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r.
Production candidate from aframe232: 5d5d3d54a4f60c6469a749317395cf8ad854c60b — Use a constant iterator extent for counted byte copies (unlanded).
No production change was made or landed in aframe233. The empty task worktree was dropped at 2026-12-06T20:16:38Z.

The aframe232 driver completed and its transfer server had exited. Its indexed refusal was read using vlog.py without a new claim or verdict load: B11524; processed 16777217; stack 464+40 B (rounded call-chain total 512 B); max_states_per_insn 85; total_states 1460664; peak_states 35076. B at 5d5d3d54a4 keeps that refusal. Verification source is the verify_commit field in prior-records.json.

BTF maps B11524 to generated line 61571, a 16-bit load into X8 from X27+3466. The retained native proof identifies P0x4b3c: ldrh w8, [x27, #0xd8a]. The preceding BTF branch is P0x4b14 and the subsequent pre-indexed byte load matches P0x4b4c. native-field.txt and btf-nearby.json preserve this mapping. The final instruction is an AND by 65535 following the typed load. The retained log identifies the stopping path; it contains 2115 instruction records with one visit each, so it does not establish the dominant state-growth sites of this B. The earlier aframe223 histogram belongs to B at b6ed7bcda4 and remains with that B.

One diagnostic-only capture was queued for this exact retained B, using agenerr21's rotating state logger, the retained aframe232 Spark inputs, the standard image and a 16 GiB guest. diagnostic-intent.json records its identity before dispatch. No new B was generated and no new indexed verdict was requested. The diagnostic does not add or replace a verdict. The local pod address is 10.42.1.20, as reported by hostname -I; the transfer server uses port 20233.

At handoff the relay request aframe233-1.sh remains queued with no .out or .rc. Transfer server PID 311109 and collection driver PID 315473 are running. Expected remote PID/log: /home/yunwei37/kprog-verify/aframe233/worker.pid and worker.log. Expected archive: /workspaces/kprog-raw/aframe233/aframe233-diagnostic-result.tar.gz. The driver waits up to 30 minutes from 20:16Z, validates the B/image/loader identity, records histogram.json and instruction-counts.json, and stops only its own transfer server after successful analysis. It never dispatches another load. Expected completion is within 10 minutes after the relay executes the request; local collection deadline is approximately 20:46Z.

Counts before -> after: named Tracee 0/1 -> 0/1; Tracee 139/169 -> 139/169; arm64 263/349 -> 263/349. Application totals inherit the supplied census; no census was run.

Exact next step: read analysis.done or collection-error.txt and relay res/aframe233-1.{out,rc}. If the remote worker finished but upload is absent, recover only its existing archive; do not dispatch the diagnostic again. If histogram.json exists, read its largest source_groups, map those sites to P using BTF and the retained proof, and implement the next joint semantics-preserving change in a fresh task worktree, keeping the rounded call-chain frame at most 512 B. Restore the saved chain ee2c0f6561, ccd43abd8a, 99eb3f6ebe, 82312ab61b, 5d5d3d54a4 only for that production change. Then generate the sole still-refused request, compare with bsame.py, claim and load a changed B once, and land when it gains.

Pending dependency: relay execution and diagnostic collection. All raw paths are under /workspaces/kprog-raw/aframe233/. No task worktree remains.
