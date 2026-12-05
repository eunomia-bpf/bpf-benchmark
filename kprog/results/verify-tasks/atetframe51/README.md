# Arm64 Tetragon saved-return provenance diagnosis

Continuation atetframe52 completed the instruction diagnosis started in atetframe51. The retained candidates remain refused. This session generated zero B and performed zero loads. The existing verdicts remain attached to their original B and source commits.

| Application / scope | Accepted before | Accepted after |
| --- | ---: | ---: |
| Tetragon inherited frame cohort | 0/16 | 0/16 |
| post-JJoagQ | 0/1 | 0/1 |
| post-BZEDvA | 0/1 | 0/1 |

Other applications and the remaining fourteen requests were not processed. These are inherited cohort counts, not a new census.

## Instruction evidence

| Request | Source candidate | Last predicate store | Predicate reload | First return-tag clear | Native helper | Refusal | Processed |
| --- | --- | --- | --- | --- | --- | --- | ---: |
| post-JJoagQ | 04a9690c12 | B524349, map +2976, value 0 | B555080 | B555086 | P0x3f4 | B554235 | 24,327 |
| post-BZEDvA | 26cf83dd07 | B524235, map +2880, value 0 | B554513 | B554519 | P0x444 | B553676 | 24,115 |

Both native helper instructions call bpf_tail_call. Their ordinary return path invokes ARM64_SIM_L_HELPER_CLOBBERS and ARM64_SIM_L_STACK_RELEASE. Each mapped predicate reload has the full u32 interval. The checker follows its nonzero branch, clearing bits 40–43 of the tag word at frame offset -160 with mask 0xfffff0ffffffffff. The saved return tag changes from 10 to 0. Native X30 restoration then reaches return dispatch with value 0 and tag 0. The existing checker refusal is `invalid func unknown#-1`.

For post-JJoagQ the native restore is P0x378 and ret is P0x380. For post-BZEDvA the restore is P0x3c8 and ret is P0x3d0. Source rendering was recovered in memory from each retained candidate and proof, with no compilation. The post-BZEDvA rendering SHA256 matches atetframe50's recorded rendering. Both recovered refusal lines match their retained BTF mappings.

The release predicates are scalar components 203040 (post-JJoagQ, MIR spill storage 985) and 192706 (post-BZEDvA, storage 992). Each has 239 stores and two reads. Both were selected for map storage and neither was marked context_tag. The physical spill analysis follows data dependencies and selected tests; it does not connect this zero-test control dependency to the guarded tag-word store. This identifies the static fact lost by the external frame stage. The source program's semantic classification is unchanged.

The JSON files retain the predicate store, reload, first tag-clear instructions, native source mapping, MIR reads, object identity and original indexed log paths. Verification revision: c65d03ba6587a59916d4e33853e8757c12664b10. The diagnosis script reads existing artifacts only.

## Saved candidate and next step

No production change was landed or committed in this session. The inherited union of candidates and its uncommitted changes was saved by wt.sh drop:
`/workspaces/kprog-raw/worktrees-saved/kprog-atetframe51-20261205T220959Z/uncommitted.patch`.
The worktree was removed. Raw evidence remains at `/workspaces/kprog-raw/atetframe51/`. No jobs remain.

Next: restore that saved union in a fresh task worktree; extend external frame-stage preservation to the release predicates controlling tag-word stores, beginning with the two measured components. Keep those facts in physical frame storage or a value-preserving compact frame representation and measure the 512-byte call-chain bound. Point prepare_ext.py, provenance.py and map_ext.py at that worktree, regenerate the two representatives with its gen.py, compare each with its most recent retained B using bsame.py, and claim/load only each different, newly reserved B once. Land after the named requests gain, then process the other fourteen. Follow design.md's requirement that B faithfully model P's corresponding memory and control-flow behavior.

External blockers: none. Landing remains contingent on a changed B obtaining the named gain. This diagnostic endpoint satisfies the task's alternative completion condition: measured cause recorded with instruction evidence.
