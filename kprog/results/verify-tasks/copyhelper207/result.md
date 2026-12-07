Copyhelper207: tail-call context provenance after the memory-domain predicate candidate

At 2026-12-07T08:26:27.899049+00:00, the copyhelper206 pipeline has exited 0. B at 4dafebaa2e2050ee228dd3ac832946dacd80a07c is refused for post-fg2gAp at B41594 / native P0x853, call bpf_tail_call, after 4,925,200 processed instructions. Reported stack is 488 bytes; the object maximum entry stack offset is 504 bytes. post-vGBOlO reuses that indexed refusal with zero additional loads. The preceding B at 6e63a81931 was refused at B51581 / P0x48de after 110,613 processed, and B at 52ed25e28d at B48790 / P0x4758 after 113,742 processed. Every verdict remains with its object and source revision.

The tail-call context argument is restored at P0x846 from private stack slot -56. An unchanged-cell proof trial stops at bpf_probe_read_user at P0x40b2. P0x40a5 sets ESI to 0x10 on its lexical predecessor path; the proof does not establish a common length across every incoming context. At P0x846 the native identity is PointerAlternatives(offsets=frozenset(), external=True), with no exact cell tag. The original stack read and checker refusal remain in place.

Production commits in /var/tmp/kprog-worktrees/kprog-copyhelper207:
- c59ea0aa16 — Preserve saved address bases and ordered copy domains. Carries the predecessor copy lowering onto master 3d10893cf1 while retaining that master's frame lowering; 3,233 insertions and one deletion, including seven freeze-record rows.
- eb7a3b2b75 — Preserve address-domain predicates in masked pointer additions. Five insertions and five deletions.
- d49ffc61fe — Preserve native entry-pointer identities through private reloads. 37 added lines including two freeze-record rows. The rule requires the same EntryPointer at every incoming native context, keeps the original read and reconstructs only the proved equal entry address. It emits zero entry-identity transports for the named program, so P0x846 keeps its fallback. This trial is not described as a solved context refusal.

Validation: two exact entry identities and seven negative unit cases pass; 108 ordered and overlapping native copy cases pass; all 256 byte-valued tag encodings retain the same selected domain; Python syntax and git diff --check pass. The old copyhelper205 worktree is saved under /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper205-20261207T081555Z and removed.

Pipeline PID 1337072 began around 08:21Z and is generating the two named requests at d49ffc61fe3e79b39a82ea3503813c1f5542df4f. Status: generation.exit=running, pipeline.exit=running. Expected completion is approximately 08:30Z, subject to generation progress. Generation processes alone have the 6 GiB limit; guest loads run outside it. Each object is compared with the retained copyhelper205 object using bsame.py. A same object or retained/busy index result stops before loading; a reserved changed object receives one stock-checker load. Verification source is d49ffc61fe. No new candidate verdict or landing is claimed.

Counts before -> recorded after: named x86 Tetragon 0/2 -> 0/2; copy/fill cohort 33/43 -> 33/43; x86 Tracee 7/8 -> 7/8. A candidate acceptance counts only after landing.

Exact next step: once PID 1337072 exits, read /workspaces/kprog-raw/copyhelper207/pipeline.exit and loads/load-decisions-post-*.json once, then loads/loads-post-*.results.json. Use coordinator/tools/vlog.py for each actual new load. If a named request gains, land with bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh land copyhelper207 and commit the verdict receipt. Otherwise map the first refusal to native P, append it beside the three recorded refusals above, and save/drop copyhelper207. For the context refusal, the next code step is an all-path reaching-length proof at P0x40b2 and disjointness from slot -56; unknown paths keep the existing lowering. No repeated claim or load is needed for a completed decision. Land or save/drop this worktree before 11:15Z.

Raw evidence, scripts, comparisons and decisions: /workspaces/kprog-raw/copyhelper207/. Outputs: gen/ and loads/. Scratch: /var/tmp/kprog-tmp/copyhelper207/; remove compiler intermediates after generation and evidence extraction. The only remaining running job is the pipeline; this session ends under the no-wait rule.

Blockers: no external blocker. The candidate context-identity proof does not establish P0x846's unique origin.
