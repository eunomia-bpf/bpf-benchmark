atetframe345: collected the first load of candidate 51a41c9668; measured scalar-restore refusal recorded.

Candidate commits, saved and unlanded:
- 5dba897a9afe7f241450dfd4d28b743f19b25a3b Recover native scan and equality lowering candidate.
- 51a41c96680154621bfdb3315afcdcc492a1e713 Lower native outer counter increment with word carry.
No production change landed in this step. The task ends at its measured-cause completion condition.

The predecessor generation completed successfully. bsame.py printed different (BTF, relocation section, executable section). The existing claim exit 1 reserved the changed B, and the Spark first load completed. Only the missing collection/indexing/mapping phase ran here; no claim, generation, load or capture was repeated. The first verdict was added to the shared index under the existing atetframe343 claim. The earlier pipeline timeout and its transferred result archive are preserved. Verification implementation commit: a8a175f07dfddceb184ddb70209e77c37ac75ac2.

B at 51a41c9668: refused at B39020 / P0x4d0, R2 invalid mem access 'scalar', processed 15,027. The log reports no jump count. Direct frame 440 B, rounded call chain 448 B, 49,789 instructions. At B33641 / P0x1894 (native LDP x20, x19, [sp,#64]), the lowered restore stores a scalar in fp-200. B39014 restores that slot into R2; B39020 performs the native 32-bit load at [x19,#4]. instruction-evidence.json retains the matching source locations and checker excerpt. This is an observed scalar-provenance failure; the source-level origin still needs tracing.

Earlier B at 18e757ef0679c4c1aa4c01cd739f8353c45403fc keeps its refusal at B63522 / P0x1b30 after 16,519,241 processed instructions and 65,537 jumps. Earlier B at 580ebaf099 keeps its refusal at B63500 / P0x1b30 after 16,748,374 processed instructions and 65,537 jumps. Candidate 44484bf59f kept the 18e757ef06 bytecode and verdict. Every verdict remains attached to its own B and generating commit.

Named accepted/total before -> after, by application: BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0. Full-application totals belong to the coordinator census.

Both task worktrees were saved and removed. Candidate atetframe343 is saved at /workspaces/kprog-raw/worktrees-saved/kprog-atetframe343-20261207T155241Z; the unused atetframe345 worktree is saved at /workspaces/kprog-raw/worktrees-saved/kprog-atetframe345-20261207T155201Z. Raw output and source maps remain at /workspaces/kprog-raw/atetframe343; this step's evidence is at /workspaces/kprog-raw/atetframe345. No generation or load job remains pending. The predecessor transfer server was PID 1710821; this step did not start or stop it.

Exact next step: in a fresh task worktree, trace native X19's stack slot and tag/payload stores before P0x1894, then preserve proved static pointer provenance through that LDP and the P0xa2c restore, keeping native payloads, flags, exits and memory accesses unchanged. Generate only post-JJoagQ, compare with /workspaces/kprog-raw/atetframe343/gen/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ/trusted_arm64.bpf.o, record frames, and claim/load a different eligible B once. Do not continue tuning the outer increment until the new first refusal is addressed.

Blocker: no acceptance to land; the next compiler correction concerns stack-restore provenance. No external blocker.
