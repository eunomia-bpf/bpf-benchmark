# xframe28 frame pilot closeout

The inherited candidate 27e287835af67af3e970b8bf74b44745728928df completed its three pilots. Two changed B objects each received their first stock-checker load; the third matched a retained B and reused its verdict. The three verdicts are refused. The candidate's +1/-1 production-line change was saved and dropped at /workspaces/kprog-raw/worktrees-saved/kprog-xframe27-20261204T074904Z; no production change landed.

| Request | Comparison | Verdict handling | First refusing instruction |
|---|---|---|---|
| post-6yvtCV | different | first load | B0, R10-536, 8-byte context spill |
| post-MtIuQx | different | first load | B1, R10-552, 8-byte zero store |
| post-XxEgoz | same | retained verdict | B2, R10-528, 8-byte zero store |

Generation source for all three: 27e287835af67af3e970b8bf74b44745728928df. Verification launcher source: 508fd438b146880fc4b7de0b44b8087745cb7257. verify-source.json retains file hashes. Decision records retain bsame comparisons, shared-index claims and additions. The first post-6yvtCV generation's allocation failure at 225.6 seconds and its isolated successful generation at 1105.8 seconds are separate retained gen.json records.

## Named cohort records

| Application | Requests | Baseline accepted/refused/generation error | Retained accepted/refused/generation error |
|---|---:|---|---|
| Tetragon | 51 | 14/36/1 | 14/37/0 |
| Tracee | 18 | 0/18/0 | 0/18/0 |

The 14 retained acceptances keep their e38ac0620c46a28069e54e4dcbd9c1dc45b39d87 source records without generation or loading here. The retained columns combine each request's existing B-specific verdicts across sources. candidate-programs.tsv separately records this candidate: Tetragon 1 refused and 36 ungenerated, Tracee 2 refused and 16 ungenerated, plus 14 retained acceptances. Candidate pending entries remain untested.

frame-causes.tsv covers all 69 named requests and names the B path, source commit, any source patch hash, log and first error. The latest retained refusal records partition into 31 frame writes (14 Tetragon, 17 Tracee), 13 scalar-address type conditions, 10 helper/program-type conditions and 1 processed-instruction-limit condition. cohort-vlog-summary.tsv retains one-line summaries; excerpts/ holds at most 21 lines from each refusing log. Every recorded verdict stays with its own B and source.

historical-frame-objects.tsv preserves the earlier source fc1c506f7228f32c1619bd483994c2153c601a00 MIR object list. Its before/packed stages record 75 objects / 579 bytes for post-MtIuQx, 77 / 595 for post-cFmuAG and 77 / 604 before packing for post-JnVyYp. historical-frame-source.json binds that list's source and patch. These are separate observations from the pilot B above.

The session followed the prompt's no-gain branch and recorded the cohort's first causes. Raw generation and load records remain under /workspaces/kprog-raw/xframe27/; closeout records are under /workspaces/kprog-raw/xframe28/. No generation or guest processes remain for this task. The requested acceptance-gaining frame reduction remains open.
