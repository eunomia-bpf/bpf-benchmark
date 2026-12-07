atetframe337: repaired a C frontend scope error in the fixed-domain comparison candidate; generation and its first-verdict pipeline are running.

Unlanded production commits:
18e757ef0679c4c1aa4c01cd739f8353c45403fc Preserve native comparison exits across iterator cleanup
6f3ac0b1eac8197ccda5c9102d2210d7996ea99e Keep native bounded comparison equality within a fixed iterator domain
71f42784385294af8893badf24af17a919eca764 Recover measured native scan-pointer lowering candidate

Candidate 403c72487a failed C generation at P0x1b38 -> P0x1b1c: an assembly branch exited the numeric iterator cleanup scope. Generation exit was 1. No B was emitted, no comparison or claim ran, and no checker load ran. Its complete generation log remains under /workspaces/kprog-raw/atetframe335/gen/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ/generation.log. This is a generation error, with no checker verdict.

The new change renders conditional exits inside the comparison iterator as C conditional branches, allowing Clang to emit iterator cleanup. Native conditions, targets, equality, read order, counter updates and NZCV are preserved. Fourteen focused comparison and stable-root tests pass. The regression compiles the emitted exits across an iterator cleanup scope; restoring the earlier assembly exits reproduces the compiler error. The design sentence is: 因为 `I` 是一个不插任何检查的纯忠实翻译器。 The predecessor worktree was saved and dropped; dependencies were recovered in the new task worktree.

Named accepted/total before -> current: BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0. Full-application counts belong to the coordinator census. Previous emitted B at 580ebaf099 keeps its refusal: 16,748,374 processed instructions, 65,537 jumps, B63500 / P0x1b30, heaviest printed backward branch B63548 -> B63489 / P0x1b04 (6,117 visits), direct frame 424 B, rounded 448 B.

Background: generation PID 1653054, completion PID 1653482, started about 14:39Z on 2026-12-07. Expected generation by about 14:49Z, then relay and first load by about 14:57Z. Outputs: /workspaces/kprog-raw/atetframe337. Source worktree /var/tmp/kprog-worktrees/kprog-atetframe337 was created about 14:37Z, TTL deadline about 17:37Z. Transfer address 10.42.1.20:47737. Verification-tool commit: 6f5979a76ee584e25d5208d04cb6db9d696d782e. Generation alone is limited to 6 GiB; the Spark guest is outside that limit. No timing run.

Exact next step: read generate.rc and finish-status.json. If generation succeeds, read candidate-bsame.txt, candidate-frame.json, claim.rc/claim.json, load-results.json, vlog.txt, instruction-evidence.json and candidate-loop-heads.json once they exist. The completion pipeline compares against the retained 580ebaf099 B at atetframe334/gen, uses the printed bsame word, keeps a same verdict, skips a rounded call chain above 512 B, and claims a changed eligible B once. Reserved exit 1 permits its first load; retained exit 0 and busy exit 3 stop. Collection durably indexes the actual verdict before source mapping. No completed claim, first load or capture is repeated.

On named acceptance, land with wt.sh land atetframe337 and commit the completed receipt. On refusal, record the first endpoint, processed/jump counts and heaviest heads beside B63500 / P0x1b30. If the log lacks state counts, take the one permitted state capture of that B; use the differing value at the heaviest head for the next semantics-preserving lowering change. If the measured cause completes this step, save/drop with wt.sh drop atetframe337 and commit the instruction result. If a phase errors, repair only its missing phase using existing claims and outputs. Before the TTL deadline, land an accepted candidate or save/drop the worktree.

Blocker: generation and its dependent first-verdict phases are running. Only dependent work remains; this session ends under the no-waiting rule.
