# Copy/fill candidate verdicts, round 82

Both named requests have retained refusals at candidate 225c923d062e9fffded89eeb79e128cadc31ae17. No production change landed. This session generated zero programs and performed zero loads; it consumed the completed round81 outputs.

Both generation records have clean, equal start/end source identities at 225c923d06, with source-content digest fe05ee3fbee67ad600162717eac56f374dc19884b1f6959e08e4a1d5e6cfd5e8. The verification source was also 225c923d06. Both objects compare different from their round79 retained objects with bsame.py (relocations of kprobe/trusted).

| Request | Application | Index decision | Retained verdict |
| --- | --- | --- | --- |
| post-fg2gAp | x86 Tetragon | reserved; one completed load in round81 | refused |
| post-vGBOlO | x86 Tetragon | retained; zero loads | refused |

The completed first load is indexed at key d73af5056b6a0c804bef78ffebfa3c695a15a9d35165254d6be1c625be3fcfec, executable digest f5c9e14790bbdb46dc2b4ec6295b3407afed5ff7a5c994845343db8fbaa31c0f. The second request matched that indexed B and context and reused its refusal. The original log remains at /workspaces/kprog-raw/copyhelper81/loads-post-fg2gAp/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp.log.gz.

The checker reports: BPF program is too large, processed 16777217 instructions, stack frame 504 B. B572970 is the last logged instruction before the processing-limit message. evidence.json retains that instruction and the nearby instruction records. That index alone does not identify the instruction causing repeated state exploration. Earlier B at ea69159e6a remains recorded as refused, processed=212719, first refusal B126020; the candidate B has its own indexed refusal. The earlier pointer-spill diagnosis and CFG correction are retained in round81.

Inherited accepted/total counts, without a new census:

| Application/cohort | Before | After |
| --- | --- | --- |
| Named x86 Tetragon requests | 0/2 | 0/2 |
| copy/fill | 33/43 | 33/43 |
| x86 Tracee | 7/8 | 7/8 |
| x86 Tetragon | 0/2 | 0/2 |
| arm64 Tracee | 26/31 | 26/31 |
| arm64 Tetragon | 0/2 | 0/2 |

The task worktree was saved and dropped at 2026-12-05T21:34Z, within its TTL. Saved patches: /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper81-20261205T213400Z. Candidate commits remain in the repository object store:

- 7b3ecd3959 Preserve source-guarded spill intervals across callback writes
- cd36d00267 Narrow source-bounded comparison temporaries to operand width
- 9832005dae Rematerialize affine spills before storage reuse
- 27d8c0df02 Separate block-local helper output lifetimes before frame reuse
- 7073955f4e Preserve displacement-only stack comparison addresses
- b104fc10d5 Reconstruct saved selections before frame storage reuse
- 7edf7bbce3 Rematerialize constants within disjoint spill regions
- 225c923d06 Preserve reconstructed selection control-flow edges

Exact next step: restore these eight saved candidate commits into a fresh coordinator-managed task worktree and collect one permitted processing-limit state diagnostic for this retained B with /workspaces/kprog-raw/xlsframe13/diagnostic/run.sh and its state_log.c. Map the most frequently visited instructions to their source operations before selecting the next lowering correction. Preserve the existing indexed refusal and gzip the full-state log after analysis.

No jobs remain for this task. Landing blocker: neither named request gained an acceptance. No paper or performance work was performed.
