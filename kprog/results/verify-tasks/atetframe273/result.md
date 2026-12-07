atetframe275 continuation of atetframe273: bounded native word-copy induction.

Commits:
108fa73612 — Retain native word-copy candidate dependencies (13 files, +2868/-333; saved stack and source interval dependencies).
eb991b3d05 — Preserve bounded native word-copy induction through numeric iteration (production 64 added lines; executable tests 115 added lines; freeze evidence 2 lines).
Source commit: eb991b3d05b022ec477095926a4c59f6b9338a84. Design basis: kprog/docs/design.md specializes a faithful ISA interpreter to the target native code.

Retained B at 14e30a9f47 refused: 16,777,217 processed instructions, frame 472 B, first refusal B15011, native LDP X30/X19 from SP with post-increment 16 (source line 4824). Its verdict was summarized once and received no claim or load. The leading measured word-copy region has 214 distinct value forms at B40796/P0x1984 (LDR X8,[X2,W9,UXTW]) and B40800/P0x1988 (STR X8,[X0,W9,UXTW]). Evidence remains in prior-instruction-evidence.json, leading-instruction-evidence.json and prior-value-forms.json.
The lowering keeps ordered word loads/stores, overlap behavior, final W8/W9 values, and CMP flags. Every source state at loop entry must prove a finite interval within 0..4095 before the stride-eight induction is represented by numeric iteration. All 31 focused tests pass; the word-copy test executes 32,768 overlap and register/flag cases. No runtime refusal is added.

State: generation-running; error: none.
Candidate frame: pending B; instruction slots: pending.
Comparisons: [].
New verdict: New candidate verdict pending.
New instruction mapping: {}.
Named counts before -> after: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Application totals remain with the census. The generation and verification commits accompany the comparison records.

Exact next step: Read complete.json once after completion exits. The existing driver finishes generation, frame measurement, bsame comparison, one claim, the reserved first Spark load, collection, indexing, mapping, and landing or saving and dropping. If outputs are incomplete, finish only that missing step.
Background PIDs: {"completion": "1197892", "generate": "1196704"}. Outputs: /workspaces/kprog-raw/atetframe273. Generation started 2026-12-07T05:44:24.602498+00:00; expected within ten minutes of start, then the reserved Spark load within 5-15 minutes of dispatch. Completion deadline is 35 minutes after driver start. The task worktree is /var/tmp/kprog-worktrees/kprog-atetframe273 (created 05:31Z; TTL below 3 hours), removed after landing or saving. Generation alone has a 6 GiB limit; the Spark guest has 16 GiB. Pod 10.42.1.20, HTTP port 57273, relay request atetframe273-1.sh.
Blockers: no landed acceptance for the named request.
