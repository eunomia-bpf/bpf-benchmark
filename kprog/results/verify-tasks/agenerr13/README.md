# Single-helper scalar-read candidate

Candidate 001fd2304b9416e6bfa4110697e98badf38779cf is committed in the agenerr13 task worktree and is not landed.
Production change: 6 added / 5 removed lines across the arm64 scalar-read header and
the shared loop header; two freeze-open rows. Scalar reads keep their caller-owned
eight-byte result, source address arithmetic, width selection and read behavior.
The byte-copy helper is inlined so the outlined scalar read is the sole .text
function. This follows design.md's ordinary pointer-operation mapping.

| Application | Named requests | Retained accepted before | Retained accepted after | Retained refused |
| --- | ---: | ---: | ---: | ---: |
| Tracee | 3 | 0 | 0 | 3 |

Named requests: post-BYpc61, post-JKA8lH, post-xKDiTz. These counts retain
the earlier per-bytecode verdicts. Candidate verdicts are pending.
Application-wide counts were not refreshed.

git diff --check and the commit hook passed. Generation uses three processes
on CPUs 8-19 with the generation-only 6 GiB limit. Guest loads run outside that
limit on Spark1/Spark2. The pipeline compares generated B with the latest
retained B using bsame.py, claims with vindex.py before the first changed-B load,
and adds accepted/refused results after receipt identity and hash validation.
A pre-checker load error keeps its claim and is recorded without a checker verdict.

Raw files: /workspaces/kprog-raw/agenerr13. Scripts: generate.sh, driver.py,
load.py, server.py, pipeline.py. Inputs: requests.tsv and before.json.
The candidate task worktree is /var/tmp/kprog-worktrees/kprog-agenerr13.
No kernel, loader, workload or performance-path changes were made.
