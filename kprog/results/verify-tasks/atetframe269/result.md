atetframe269: static-trip-count fixed stack release.

Commits:
dfe206331a — Retain constant-address stack release candidate dependencies (13 files, +2863/-336; restored saved source and focused tests).
24575c9c05 — Use constant arena coordinates for helper stack release (3 files, +32/-17; restored predecessor candidate).
f5a595fd46 — Use a static trip count for fixed stack release (2 files, +6/-5; production macro and freeze evidence).
Generated source commit: f5a595fd46df7dc7c821c816404c792271ddd248. Design basis: kprog/docs/design.md, specialize a once-verified faithful ISA interpreter to target native code.

Prior B at 335e4e7ba1: refused at B16040 / P0x1978 (add sp, sp, #0x50), processed 16,777,217, frame 456 B. Its retained tail has release cursor values 113,114,115 and arena offsets 241,242,243. BTF maps the instruction to line 19225, after the map lookup and paired restores. The prior verdict was summarized once and received no new claim or load. Evidence: instruction-evidence.json and prior-refusal-tail.txt.
The fixed release now predicates each byte inside a static-trip-count loop instead of a data-dependent exit. Clipped endpoints, independent ascending environment reads, signed wrap and intersecting scalar tags are preserved. Both executable boundary tests pass.

State: saved-and-dropped. Error: none.
Candidate direct frame: 464 B; instruction slots: 158542.
Comparison: [{"key": "arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA", "post": "post-BZEDvA", "comparison": "different: rel .relkprobe/trusted sec kprobe/trusted", "claim_exit": 1, "source_commit": "f5a595fd46df7dc7c821c816404c792271ddd248", "verify_commit": "c65d03ba6587a59916d4e33853e8757c12664b10"}].
New load summaries: /workspaces/kprog-raw/atetframe269/results/atetframe269-001/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA.log.gz	refused	B15726	BPF program is too large. Processed 16777217 insn	processed=16777217	stack=464
Named application counts before -> after: Tetragon 0/1 -> 0/1; BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tracee 0/0 -> 0/0. Full application counts remain with the coordinator census. Verification commit comes from candidate-comparisons.json; before generation it is c65d03ba6587a59916d4e33853e8757c12664b10.

Exact next step: Preserve the indexed verdict; map the first refusal in post-BZEDvA.context.vlog.txt using the new BTF and native proof, then specialize the measured value form with native semantics retained and frame <=512 B. Do not claim or load this B again.
Background PIDs: {'load-server': '1165596', 'completion': '1160769', 'generate': '1159216'}. Outputs: /workspaces/kprog-raw/atetframe269. Generation started 05:04Z, expected by 05:14Z. A reserved first Spark load is expected within 5-15 minutes after relay dispatch. Completion deadline is 35 minutes from its start; task worktree created 05:02Z, removed on landing or saving and dropping. Generation alone is limited to 6 GiB; the Spark guest has 16 GiB. Pod address 10.42.1.20, HTTP port 57269, relay request atetframe269-1.sh. No performance run.
Blockers: named request has no landed acceptance.
