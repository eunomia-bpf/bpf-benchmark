# arm64 scalar-read call typing

The three Tracee requests post-BYpc61, post-JKA8lH and post-xKDiTz each
received one changed-B load for source and verification commit
001fd2304b9416e6bfa4110697e98badf38779cf. The bsame comparisons were different;
the index claims and final refusals are retained in
/workspaces/kprog-raw/agenerr13/records.json.
The named cohort retains accepted 0/3 -> 0/3 and refused 3/3 -> 3/3.

| Request | Verdict | First call | Processed instructions | Frame summary |
| --- | --- | --- | --- | --- |
| post-BYpc61 | refused | B281 | 253 | 296+0 |
| post-JKA8lH | refused | B281 | 253 | 296+0 |
| post-xKDiTz | refused | B294 | 262 | 328+0 |

The first refusal is R2 is not a scalar, followed by Caller passes invalid
args into func#1. The emitted global function declares its base as an integer,
but the call retains the context pointer type. instruction-evidence.json
retains each call's instruction context; previous-verdicts.json pins its B,
context, checker log and commit. The completed transfer server PID 706320
was stopped after collection.

Commit 71557c43e1 follows design.md's rule that per-instruction handler memory
accesses use ordinary BPF pointer types and the checker checks them with its
existing rules. It makes the scalar-read function local, declares its base as
const void *, and retains call-site typing. Read widths, displacement arithmetic,
the caller-owned result slot and the one-function .text layout are preserved.
This follow-up changes four production lines and removes five; its freeze row
is the only additional file change. The preceding candidate 001fd2304b changes
six production lines and removes five, plus two freeze rows.

Generation uses the existing agenerr13 worktree and its gen.py with three workers
on CPUs 8-19. The 6 GiB limit applies to the generation subprocess only.
driver.py compares each B with the latest indexed retained B using bsame.py and
claims a changed B before packaging one load. The Spark guests run outside that
generation limit. The candidate's generation, comparison and load results are
pending; it has no acceptance gain recorded. Both production commits remain
unlanded. No timing runs were started.
