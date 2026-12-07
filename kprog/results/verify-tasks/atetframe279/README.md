atetframe279: preserve the native word-copy index at iterator exit.

Commits:
b76f93623c — Retain source interval and ordered-copy continuation (saved 1f185643f8 dependencies; 16 source/test/evidence files).
df7cce5ecc — Preserve the native word-copy index at iterator exit (12 production additions/one deletion; 16 focused test additions).
Design basis: kprog/docs/design.md specializes a faithful ISA interpreter to the target native program.

Recorded predecessor B at 1f185643f8: refused after 759302 instructions at B56853 / P0x1a04, frame 472 B. The byte-copy tail receives a full 32-bit index at the numeric iterator exit. This follows the earlier processing-limit record at B21395 / P0x195c (16777217 processed instructions); both records are kept.
Measured source invariant: all four contexts establish W1 <= 4096 at P0x1980. Both native word-copy result registers equal max(8, W1 rounded down to eight). The continuation reconstructs those exact final values after the numeric iterator; its finite mask removes only high bits the established source interval makes zero. Ordered memory operations, overlap behavior, source conditions and compare flags remain native.
Validation: 10 focused tests pass, including 32776 executable ordered-overlap/register/flag cases and all exit-index values through the 4096 endpoint. The predecessor B received no new claim or load.

State: saved-and-dropped; error: None.
Source commit: df7cce5ecc032e2e4a1f6e416a2809f156a11531.
Candidate frame: 472 B; instructions: 167238.
Comparison summary: [{"post": "post-BZEDvA", "comparison": "different: rel .relkprobe/trusted sec kprobe/trusted", "claim_exit": 1, "source_commit": "b76f93623c8b10a0e7de889cc2e7ed81e1474c4d", "verify_commit": "c65d03ba6587a59916d4e33853e8757c12664b10", "retained_verdict": null}].
Candidate verdict: refused.
Candidate instruction evidence: {"request": "post-BZEDvA", "source_commit": "df7cce5ecc032e2e4a1f6e416a2809f156a11531", "summary": "/workspaces/kprog-raw/atetframe279/results/atetframe279-001/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA.log.gz\trefused\tB57216\tBPF program is too large. Processed 16777217 insn\tprocessed=16777217\tstack=472", "first_refusal": {"B": 57216, "opcode": 121, "registers": 51, "offset": 0, "immediate": 0, "source": {"B": 57193, "file": "/var/tmp/kprog-tmp/atetframe279/gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/cache/.build-745faf3835512ef2d98bd0a82f00c66362cf6993326f8a06d060b50cb99414c2-ph_n8lwb/generated/trusted_arm64.bpf.c", "source": "\tARM64_SIM_BPF_CALL_bpf_map_lookup_elem();", "line": 19109, "column": 2}}}.
Named counts before -> after: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Application totals remain with the coordinator census.

Exact next step: Read candidate-instruction-evidence.json and its vlog summary; continue from the first recorded refusal without reloading this B.
Background PIDs recorded at launch: {"generate": "1232339", "completion": "1234538", "load-server": "1238863"}. Outputs: /workspaces/kprog-raw/atetframe279. Generation started 2026-12-07T06:16:55.880487+00:00; expected within ten minutes, then one Spark load within 5–15 minutes of dispatch. Completion deadline: 35 minutes after launch. A completed state means those generation/completion processes have exited; the transfer server is stopped after collection.
Task worktree: /var/tmp/kprog-worktrees/kprog-atetframe279; completion lands or saves and removes it. Generation alone has a 6 GiB limit; guest memory is 16 GiB. Transfer port: 57279; driver uses the current pod address.
Blockers: no landed acceptance for the named request; see the exact next step.
