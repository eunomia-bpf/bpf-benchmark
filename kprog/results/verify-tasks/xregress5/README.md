# x86 Tetragon frame regression

Snapshot 2026-12-04T04:44:36.928614+00:00. The fourteen named Tetragon requests retain their accepted e38ac0620c B and its verdict. Their later B in the 0040Z census has fourteen refusals. This receipt compares those artifacts separately. The native P bytes are identical across the fourteen requests; native-P-sha256.json records every request input.

| Application | Selected | Before accepted | Before refused | Candidate accepted | Candidate refused | Candidate pending |
|---|---:|---:|---:|---:|---:|---:|
| bcc | 1 | 1 | 0 | 1 | 0 | 0 |
| cilium | 0 | 0 | 0 | 0 | 0 | 0 |
| katran | 1 | 1 | 0 | 1 | 0 | 0 |
| otel | 0 | 0 | 0 | 0 | 0 | 0 |
| tetragon | 14 | 0 | 14 | 14 | 0 | 0 |
| tracee | 0 | 0 | 0 | 0 | 0 | 0 |

Before selects the named later-generation Tetragon refusals and the retained BCC/Katran compatibility acceptances. Candidate counts describe the RSP-only change. Application-wide counts remain with the coordinator census.

The newly generated task-base representative uses 1312 frame bytes and is refused at B7, an initial write to stack -520, after 8 processed instructions. Source 5703027559 generates a 384-byte frame and receives acceptance after 2875811 processed instructions. Source 29ac320f1b generates the same checker-relevant B as 5703027559 and retains that verdict. Source 0dfb182f74 generates a 1232-byte frame and is refused at B9, an initial write at -536, after 10 processed instructions. points.json and the per-point source snapshots identify the source and compiler binaries. The 525ca3f722 intermediate frame declarations total 2572 bytes.

Adjacent introducing pair: {"good": "29ac320f1b387636c9d780345fcfc464bb9d09eb", "bad": "afcf5a63171e508fc0c4d001bb5fe969e821d492"}.
Production commit: 9057e1740d14d15df012888118275ae873436788. Landed and pushed on master. The earlier candidate fc31a604cf26d4e1335420136170b84e1d8d72f5 was saved by the three-hour worktree reaper; the identical production change was committed on current master and landed with wt.sh.

The landed change preserves ordinary C entry-base addition for the known RSP read arm. Other registers retain their existing tag-arm addition. landed-production.patch records the production change. It changes one operation representation and adds one explanatory comment, plus the dated freeze-open record. Design basis: kprog/docs/design.md specializes the faithful ISA interpreter to P and compiles B for the stock verifier. The checker, native P and timing paths receive no source changes.

Each generated B is compared with bsame.py. Equal accepted B retain acceptance. A different B/context uses vindex claim before its first load and add afterward. Load identity files name the actual verification utility commit and binary/kernel hashes. This task has 8 completed physical checker logs; vlog-summary.tsv is the first view of each and verifier-logs/ preserves the complete compressed output.

The first midpoint generation attempt records a missing intermediate path after an accidental duplicate controller shared its scratch directory. Its generation-error record stays under 52be35a0105c07a928e62e85adc6c55461049dc6/interrupted-generation. The duplicate processes were stopped. Later source points use serial source restoration, with byte hashes in source snapshots. No timing run occurred.

Final landing validation: all sixteen B regenerated on source 82cbef8fe7c885ddf6061c3380cc2395933a0389 are accepted. 16/16 compare same with their accepted candidate B using bsame.py. final-retained-comparisons.json names both artifacts per request; final-decisions.json records the retained or first verdicts. Final validation made 0 new physical checker loads. Source-deltas.json confirms that source 82cbef8fe7c885ddf6061c3380cc2395933a0389 equals landed 9057e1740d across the generation paths. The landing rebase included verifier_shaping.py and x86/trusted_specializer.py changes, so the final generation includes those changes. Earlier landing-* records preserve the preceding source dd3480d23c validation.

Attribution: 29ac320f1b is the accepted source point immediately before the relevant generator change. Its source under the generation paths above equals the immediate parent of afcf5a6317. afcf5a6317 is the first refusing point, with 2576 frame bytes. Its B reuses the indexed refusal from the 525ca3f722 source trial: invalid write to stack R10 off=-520 size=8 at B9, 10 processed instructions. The opaque RSP addition introduced there prevents the ordinary affine entry-base expression from folding; the repair retains that expression for RSP while keeping the mixed-tag type-arm operation.

The original afcf5a6317 receipt covers Katran post-nviD7W only; the following partial-register repair also gains that same request. Its accepted B remains accepted here. BCC post-9830Es remains accepted as the second selected compatibility request. Scope review: production code +2/-1, freeze record +1; the patch preserves native integer-add semantics and introduces no predicate, check or new refusal.

Next: the coordinator's master census incorporates the fourteen recovered Tetragon requests and checks other applications. Application-wide totals remain with that census. No active jobs or task blockers remain.
