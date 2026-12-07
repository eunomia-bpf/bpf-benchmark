# vfhist9: rematerializing pure global-address frame values

Named request post-x5cCW4 (Tracee): 0/1 before, 0/1 after the completed prior-candidate load. Historical application counts remain Tracee 75/95, Tetragon 18/38 and OTel 6/6; total 99/139. No census was run.

The vfhist8 completion driver stopped at missing recorded inner-map shapes before any claim or load. This task reused the retained shapes from vfhist4, whose provenance is the indexed context recorded by vfhist3. B generated at 4bc7e327129b37d428029169fdd8b19eb3c01ff8 differs from the retained comparison objects. Claim exit 1 reserved its first load; that load refused at B369, an eight-byte stack write at offset -528, processed 344 instructions, stack 512+0. Index add exited 0. Verification source was 49958fd987ad5a50c1838e7caeeab0641b36702c. The previous worktree was saved and dropped after this verdict.

Candidate commits in the vfhist9 worktree:
- 469c39d9d6: Pack direct frame value webs by byte interference (277 production lines and two freeze rows; restores 4bc7e32712).
- 93ffc00abe: Rematerialize identical global-address frame values (64 added/4 removed production lines and one freeze row).

The new transformation reconstructs pure global-address expressions at direct eight-byte reloads when all reaching definitions have the same recipe. It retains volatile accesses, rejects undefined reaching values, and invalidates tracked expressions on physical register definitions and call clobbers. Sixteen focused checks passed, including equal and unequal branch joins, address offsets, calls, subregister definitions, volatile reads and writes, and the previous byte-interference cases. The design basis is kprog/docs/design.md's specialized faithful interpreter compiled into B for the stock checker.

The prior clique contains address recipes in original objects 530, 534, 527 and 531. Object 530 holds __x86_sim_stack_arena+296 and object 534 holds proc_info_map. Address-slots.json preserves the block-local expression inventory; it does not assert that every web of those objects has the same recipe. Diagnostic frame measurement and the selected-web site capture are running.

Raw records are /workspaces/kprog-raw/vfhist9/. Compiler products are /var/tmp/kprog-tmp/vfhist9/. Worktree /var/tmp/kprog-worktrees/kprog-vfhist9 holds both unlanded commits. No candidate source has landed.

Background jobs started by this task:
- PID 955246: selected clique-member sites, output clique-sites.json and sites.log; expected by 2026-12-07 02:52 UTC.
- PID 958976: independent candidate frame layout, output frames.json, webs.json, interference.json.gz and diagnose.log; expected by 2026-12-07 02:51 UTC.
- PID 960181: generation and completion driver, output gen/, generate.log, candidate-comparisons.json, candidate-completion.json, guest-002/ and candidate-vlog.txt; expected by 2026-12-07 03:00 UTC. Only generation is limited to 6 GB. Guest loads run outside that limit.

The driver compares regenerated B against the just-indexed 4bc7e32712 object and the retained 022f0a75bc object, stops at bsame same or claim exit 0/3, and loads a changed B once after claim exit 1, then records its verdict with vindex add.

Exact next step: read these outputs without regenerating or repeating a claim/load. Summarize guest-002's log with vlog.py. If post-x5cCW4 gains, land with wt.sh land vfhist9 and retain both B-associated verdicts. Otherwise record the exact frame/instruction evidence, save/drop vfhist9 and continue from the remaining measured cause. Commit final receipts with csub/commit.sh. Remove only finished compiler products; all raw logs, measurements and results remain. The continuation must land or drop this worktree before its three-hour TTL.
