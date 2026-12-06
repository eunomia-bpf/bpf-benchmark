aframe148: preserve arm64 stack tag-word coordinates
Request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY (Tracee).
Candidate production commit: 0c6acf17dbe1f158b5fbe2d86ce688d779928c19 — Preserve known tag-word coordinates during arm64 stack writes.
Disposition: completed; landed=False, saved-and-dropped=True.
Tracee named cohort before: 0 accepted / 1 refused; after: 0 accepted / 1 refused.
Other applications: zero generations and zero loads. Application totals remain with the coordinator census.

The restored copy-tail chain is followed by one new lowering: capture the tag coordinate before the empty identity asm on the payload index; recognize compile-time zero predicates; use one fixed tag-word access when its word is constant even while its nibble varies. The complete all-word masked update remains the fallback. Architectural payload writes, ownership, register updates and independent return-tag semantics are retained. This follows the faithful-interpreter sentence in kprog/docs/design.md; P, the checker and the execution path have no changes.

Measured local checks: 81,920 executions of the actual tag-update macro match its packed-tag reference for indexes 0..159, tags 0..15 and 32 word patterns each. The BPF bounded-word fixture goes from 88 to 30 instructions and from five tag updates to one (five initialization writes excluded). The fixture covers a 64-byte word range including the requested 40-byte window.

Full request: {"before": {"instructions": 28410, "anchor_instruction_total": 1927, "anchor_frame_stores": 97}, "after": {"instructions": 28092, "anchor_instruction_total": 1787, "anchor_frame_stores": 92}}

B comparison: different: rel .relkprobe/trusted sec kprobe/trusted
Index claim exit: 1 (0 retained; 1 reserved; 3 busy).
Actual first-load result: {"key": "arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY", "app": "tracee", "entry": "vfs_writev_magic_return", "rc": 2, "status": "refused"}
Checker summary: /workspaces/kprog-raw/aframe148/result/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY.log.gz	refused	B8043	BPF program is too large. Processed 16777217 insn	processed=16777217	stack=440
Generation exit: 0; generation-only virtual-memory cap 6 GiB.

Exact next step: inspect instruction-evidence.json and the retained verdict; continue the measured remaining tag/index states from the saved candidate if refused. Restore the saved commit through wt.sh for the next named-request compiler step.

Raw evidence: /workspaces/kprog-raw/aframe148/. The initial generation was stopped before a verdict to refine constant-zero recognition; its log is retained. Production source is committed in the task worktree; it reaches master only on a named-request gain.
