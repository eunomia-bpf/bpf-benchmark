Tracee post-LSEu4v: before 0/1 accepted; after on landed source 0/1 accepted. Recorded x86 baseline 299/385; whole-application totals belong to the census.
Candidate cb8811f95a proves an existing native length clamp along predecessor paths, following source reconstruction 5131cb7012 of saved 73e8f7449c and f47f805798. Source memory order, recovered faults, scalar operations, and residual tails are preserved. Four focused tests pass. Rendering changes word-copy numeric iterators from two to three and removes native P0x419f's ordinary backedge.
Outcome: changed B refused; one load; indexed. Candidate verdict: refused. Error: none. Frames: {'object': '/workspaces/kprog-raw/xlsframe100/gen2/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v/trusted_x86.bpf.o', 'frames': {'.text': {'bytes': 0, 'rounded': 0}, 'kprobe/trusted': {'bytes': 504, 'rounded': 512}}, 'rounded_chain': 512}. Production landing: False.
Retained B at f47f805798 remains refused at B202006, processed 16777217, caller 504 B, rounded chain 512 B. Its indexed verdict is unchanged. Counters and state text are distinct retained diagnostic runs of that B. No old B is reloaded.
Grouped diagnostics retain B at f47f805798 and its indexed refusal. The full aggregate counters are from xlsframe99; the rotating state suffix is from xlsframe98, a separate diagnostic of the same B. Their visits are not aligned chronologically. The aggregate has four unassigned visits beyond the request's reported processing count.

Native CFG grouping resolves 14,619,314 of 16,777,221 aggregate visits; 2,157,907 visits retain unresolved BTF attribution. There are 3,191 native basic blocks, 73 native natural loops, and 126 native calls. Call regions form a disjoint partition by nearest dominating native call block. Three regions use the bufs map:

| Native call | Region visits | Actual lowered map-lookup visits |
| --- | ---: | ---: |
| P0x1654 | 7,793,735 | 91 at B145390 |
| P0x3f34 | 3,642,740 | 76 at B265868 |
| P0x4911 | 2,303,488 | 326 at B303263 |

Together these regions account for 13,739,963 visits (81.9% of the aggregate). The leading native basic blocks are P0x41bb..0x41c1 (399,642), P0x4be5..0x4bf6 (313,644), P0x418e..0x419f (220,968), P0x2683..0x2699 (151,269), and P0x4bd0..0x4bdf (147,738). Native loop groups include nested loops and do not add to the total.

The retained lowered CFG has 204,619 basic blocks and 225 natural loops, 83 visited. Their visited bodies account for 1,034,295 visits (6.2%); 15,742,926 visits are outside these loops. The largest lowered loop is the ordinary word-copy loop at B567463, corresponding to P0x418e..0x419f. It has 276,192 grouped visits and 6,144 processed header visits. It contains no numeric-iterator call. Its states are absent from the retained text suffix, so no register-state distribution is assigned to that loop.

All 44 loop heads observed in the retained suffix are numeric-iterator loops. The suffix has 578,978 instruction records and 1,256 processed loop-header visits. Each printed iterator reference set has at most three observed header visits. Explicit safe records at the iterator calls account for all observed header visits together with processed call instructions:

| Header | Full aggregate header visits | Suffix headers | Printed reference sets | Suffix non-backedge / backedge arrivals | Processed next calls / explicit safe |
| --- | ---: | ---: | ---: | ---: | ---: |
| B303446 | 2,047 | 42 | 18 | 18 / 24 | 30 / 12 at B303448 |
| B322297 | 2,469 | 30 | 14 | 14 / 16 | 16 / 14 at B322299 |
| B193271 | 1,967 | 19 | 7 | 7 / 12 | 13 / 6 at B193273 |
| B316942 | 1,493 | 146 | 55 | 55 / 91 | 91 / 55 at B316944 |
| B429630 | 1,413 | 14 | 5 | 4 / 10 | 9 / 5 at B429632 |
| B323388 | 1,368 | 18 | 6 | 6 / 12 | 12 / 6 at B323390 |

A reference set already present at the start of the suffix can contribute a backedge without its first arrival. The safe records are measured pruning at the call sites; there is no claim that every differing printed field participates in the checker's live-state comparison. Reconstructed snapshots begin at full from/to checkpoints, apply printed instruction deltas, and remove call-clobbered registers. Printed deltas can omit dead-register changes.

At B316942, the first observed states of 55 reference sets differ in R8: 43 have unsigned 1..4095 and 12 have constant 1. R8 does not change within any one reference set. fp-272 has mmmm6, 0, scalar(), or mmmm0 across reference sets and stays unchanged within each. fp-472 has unsigned 1..4095, scalar(), or unsigned 2..4095 across reference sets and stays unchanged within each. R7 changes within all 55 sets as the iterator index is loaded; its first observed values also vary across incoming contexts. The complete differing-register and stack-slot distributions, normalized scalar identities, and example projections are retained in loop-states.json. These observations establish repeated incoming contexts and actual pruning in the sampled numeric loops. They do not establish failed convergence in the unsampled ordinary word-copy loop.

The production candidate addresses a concrete missed precondition proof in that ordinary loop. Native P0x40bb compares ESI with 4096; P0x40c1 branches to P0x40d0 for smaller values, and P0x40c3/P0x40cb clamp the remaining path to 4095. The actual predecessor path to the copy guard is P0x40d0 -> P0x417c -> P0x4185. It preserves ESI. The old lexical scan also reads unrelated branch arms, including P0x412a's ESI write, and therefore fails to recognize the clamp. The new predecessor-path proof excludes arms that cannot reach the guard, checks every reaching path for length writes, and rejects external direct entries and address-taken entries. It uses the existing counted word-copy lowering, preserving ordered loads/stores, recovered faults, arithmetic, comparison flags, and residual tails.

Four focused checks pass, including rendered copy differential execution, a harmless intervening branch arm, a length write on a reaching path, a bypassed clamp, and a cross-function direct entry. On post-LSEu4v, rendering increases numeric word-copy loops from two to three and removes the P0x419f ordinary backedge. No source-program, checker, kernel, loader, benchmark setting, performance, or paper change is made. The candidate's rounded chain, byte comparison, indexed claim, first changed-B load, and landing remain the generation pipeline's next steps.

validate_evidence.py checks counter conservation, the disjoint native call-region partition, all recorded lowered CFG backedges including fallthrough edges, and exact processed-call/safe accounting for all 44 sampled numeric loops. Its checks pass.

Exact next step: Read pipeline-status.json, frames.log, bsame.log, claim.log and summary.log. If there is a new refusal, inspect its first instruction against native P using candidate cb8811f95a. Keep all earlier indexed verdicts. Continue only this still-refused request; compare the next B before a claim and load only a newly reserved B once.
Blockers: no landed acceptance gain.
Background: this pipeline has finished; no task job remains. Raw evidence: /workspaces/kprog-raw/xlsframe100.
