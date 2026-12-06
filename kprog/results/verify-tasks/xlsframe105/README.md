Tracee post-LSEu4v: before 0/1 accepted; after on landed source 0/1 accepted. Candidate verdict pending. Recorded x86 baseline 299/385; other application totals belong to the census.

Production candidate 21032bca62e5d871790772e15996a89591f195b8 specializes the saved-cell allocation test at an agreed aligned RSP coordinate. The original raw-read order, saved payload, tag filter, scalar/map-value alternatives and register writes remain. Below-RSP and unaligned loads retain the general reader. Design: kprog/docs/design.md requires the faithful ISA interpreter specialized to P with the same effective address for every access.

Five fixed-stack tests pass, including 96 comparisons with the original reader and 156 saved-value/tag register comparisons; five restored word-copy tests pass.

Retained B at 66ab8949cc remains refused: 16,777,217 processed instructions, stop B304536 in P0x49d5 ADD; caller frame 504 B, rounded chain 512 B. Its verdict is unchanged. The one state-count diagnostic captured 568403 instruction visits, including 978 at B304597 and 944 at B304598 in x86_sim_bpf_copy_bytes, kprog/formal/c/VerifierLoopShaping.h. The fused native copy begins at P0x49eb. Its full-state capture is retained compressed. The first diagnostic runner attempt exited before any B load because its guest-driver path was absent; the corrected attempt made the one diagnostic load.

Direct-CFG MOV-definition candidates for cell -264 are P0x5025/P0x5076. Cell -256 has candidate P0x165c with ten intervening calls recorded separately. Source may-tags remain 65; no tag is forced.

Committed candidate chain, not landed:
21032bca62e5d871790772e15996a89591f195b8 Specialize allocation facts in fixed native stack reloads
26f3953e050e93220ff894e0e2d2aecdd06d4ec6 Keep existing native capture and fusion order before fixed reloads
6ae32bf723e77cefd07148e48a6092716c2d6bec Specialize native RSP reloads at proven stack coordinates
43d8952263dd1255316f5bebdf145edc5664e1cf Preserve proven word-copy index intervals in numeric iteration
0f8f8de78ed31c164936aec1bfec602a04a21ba5 Restore measured Tracee lowering for counted-copy interval analysis

Background: pipeline PID 528194; generation PID 528199. Started 2026-12-06T22:43:05Z; expected generation completion around 23:00Z from the preceding 919-second generation. The pipeline owns /var/tmp/kprog-worktrees/kprog-xlsframe105 and will compare against retained B at 66ab8949cc with bsame.py, reuse same/retained verdicts, reserve a changed B once, load it once, index its verdict, and land on acceptance or save/drop on refusal. Generation alone has the 6 GB limit. Rounded call frames above 512 B stop before load. Final outputs: /workspaces/kprog-raw/xlsframe105/pipeline-status.json, summary.log, frames.log, bsame.log, claim.log, receipt-final.log and result.md. It updates the coordinator result and commits the final receipt automatically.

Exact next step: Read pipeline-status.json and the final receipt without repeating a claim or load. If the candidate is refused, map its first stop; the retained diagnostic identifies the bounded byte-copy iterator at P0x49eb as the next measured lowering target, preserving per-byte reads/stores, first-zero exit and exact count. If accepted, confirm the landing and let the census update application totals.

Blockers: no candidate verdict yet. Raw evidence: /workspaces/kprog-raw/xlsframe105. Diagnostic job has finished; only the generation/validation pipeline remains.
