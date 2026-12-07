atetframe270: fixed stack release from the clipped lower bound.

Commits:
3e656c498a — Retain fixed stack release candidate dependencies (13 files, +2868/-333; restore saved dependencies and tests while retaining the current map-pointer observation).
14e30a9f47 — Start fixed stack release at its clipped lower bound (2 files, +8/-7; production macro and freeze evidence).
Generated source commit: 14e30a9f47b3777622ee71328d32c49f6cc3dbac. Design basis: kprog/docs/design.md, specialize a once-verified faithful ISA interpreter to the target native code.

Prior B at f5a595fd46: refused at B15726 / P0x1978 (add sp, sp, #0x50), processed 16,777,217, frame 464 B. BTF maps B15726 to source line 19225. The retained tail has clipped bounds 80 and 160; the cursor traverses 0 through 23 before it can issue an environment read. Evidence: prior-instruction-evidence.json and prior-value-forms.json. The prior verdict received no new claim or load.
The fixed release now enumerates at most COUNT bytes beginning at the clipped lower bound. Clipped endpoints, independent ascending environment reads, signed wrap and intersecting scalar tags are preserved. Both executable release boundary tests pass. The 27 restored frame-storage tests pass when invoked from their module directory; the earlier root invocation's two import errors remain in dependency-tests.log.

State: saved-and-dropped. Error: none.
Candidate direct frame: 472 B; instruction slots: 167215.
Comparison: [{"key": "arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA", "post": "post-BZEDvA", "comparison": "different: btf rel .relkprobe/trusted sec kprobe/trusted", "claim_exit": 1, "source_commit": "14e30a9f47b3777622ee71328d32c49f6cc3dbac", "verify_commit": "c65d03ba6587a59916d4e33853e8757c12664b10"}].
New load summaries: /workspaces/kprog-raw/atetframe270/results/atetframe270-001/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA.log.gz	refused	B15011	BPF program is too large. Processed 16777217 insn	processed=16777217	stack=472
Named application counts before -> after: Tetragon 0/1 -> 0/1; BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tracee 0/0 -> 0/0. Pending work adds no verdict. Full application counts remain with the coordinator census. Verification commit is recorded in candidate-comparisons.json when generation finishes.

Exact next step: Preserve the indexed verdict. Map the first refusal in post-BZEDvA.context.vlog.txt through the new BTF and native proof, then change the measured value form with native semantics retained and frame <=512 B. Do not claim or load this B again.
Background PIDs: {'load-server': '1181848', 'completion': '1174722', 'generate': '1173736'}. Outputs: /workspaces/kprog-raw/atetframe270. Generation started 2026-12-07T05:18:19.260789+00:00, expected within 10 minutes. A reserved first Spark load is expected within 5-15 minutes after relay dispatch. Completion deadline is 35 minutes from its start. Task worktree is removed on landing or saving and dropping. Generation alone is limited to 6 GiB; the Spark guest has 16 GiB. Pod address 10.42.1.20, HTTP port 57270, relay request atetframe270-1.sh. No performance run.
Blockers: named request has no landed acceptance.
