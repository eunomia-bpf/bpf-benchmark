# aframe20: finite copied-pointer provenance and loop diagnosis

The candidate removes the unknown-read fallback in the complete layout
analysis of Tetragon post-3JT6pR. The auxiliary cell count is 62 before and
35 after. This is a compiler layout result. Newly generated B and a stock
verifier load remain the next step.

## Retained counts

| Application / named cohort | Before accepted | After accepted |
| --- | --- | --- |
| Tetragon | 0/33 | 0/33 |
| Tracee | 1/16 | 1/16 |
| Six named Tetragon requests | 0/6 | 0/6 |

There are zero new generations and zero new loads in this session. The
accepted predecessor post-NseALb remains in the retained Tracee count.
Application-wide counts come from the coordinator census.
Verification-tool commit: c6db3ef927932077af2c9cbe7b9507c483d222f9.

The retained post-3JT6pR and post-7d0EC6 logs both report B0, invalid write
to stack R10 off=-592 size=8, processed instructions 1. baseline-vlog.txt
contains their vlog.py summaries. The four later inherited logs are already
committed in aframe19: post-7Jk1zZ, post-BZEDvA and post-HE6rjy refuse at
B486686, fp-520 size=4, processed 1212; post-JJoagQ refuses at B486364,
fp-520 size=4, processed 1111. Those B files were not loaded again.

## Production candidate

- d240432022d82894d0361a3c3f3be0ae214f723e: inherited immediate ADDS/SUBS
  stack-alias transfer, equivalent to predecessor 8b729a416e.
- d435ce96eab11e80e41e6b851a641c992f06e4e3: copied-provenance join;
  the complete hash is also recorded in checkpoint.json.

The second commit changes only arm64_abi.py, +14/-1 lines. For each full
copied word, it joins the pointer values from the finite source stack slots
and the external alternative. Unknown values and overlapping pointer
fragments retain unknown provenance. Both commits follow the design's
specialization of a faithful target-ISA interpreter.

The task worktree was dropped after the completed diagnosis step. Both
commits and their patches are saved under the directory in drop.txt. Neither
commit landed on master. No frozen P, timing entry, checker or kernel changed.

## Evidence

Five focused cases pass: shared external provenance, a common stack target,
two stack targets, an unknown source word, and a partially overlapping
pointer. Eight inherited immediate arithmetic/direct-or-joined cases and
the loop-widening check pass. Their scripts and actual outputs are retained.

On the same retained proof object (SHA-256 in layout-before.json and
layout-after.json), the complete analysis changes unknown_reads from true
to false, read-set entries from 52 to 51, and auxiliary cells from 62 to 35.
The native stack extent remains -496 to 0. This does not establish the
compiled B frame size or verifier acceptance.

At P+0x794, the mixed {-240, external} source now copies False to -216;
P+0x798 loads external provenance, and P+0x7b8 reads through x2=False with
ghost=False. At P+0x900, the mixed {-248, external} source similarly retains
the copied external provenance. The loop helper at P+0x93c has external
source x2=False, ghost=False. P+0x944 loads x8=False, ghost=False from
stack -112; P+0x94c saves that value in its pair store. P+0x998 also has
x2=False, ghost=False. loop-summary.json retains the incoming and outgoing
states, including the pointer maps. No P-side defect is established.

## Exact next step

After allctime3 lands its MIR metadata compaction, create a fresh task
worktree and apply the two saved candidate commits in order. The generation
source must include both candidates and the landed compactor before a job
starts. Read arm64_abi.py's helper-copy branch, copy-checks.json,
layout-before.json, layout-after.json and loop-summary.json first.

Generate post-3JT6pR, post-7d0EC6, post-7Jk1zZ, post-BZEDvA, post-HE6rjy
and post-JJoagQ from that worktree, serially for the heavy requests under
the task memory allowance. Start requests from aframe18/requests.tsv and
the inherited aframe14 request rows. Compare each B with its retained B
using bsame.py before loading. Load each changed B once, summarize each log
with vlog.py, and land only after a named acceptance gain with no named
accepted loss. Keep aframe18 and inherited generation processes intact.
At the checkpoint allctime3 still had uncommitted verifier_shaping.py
changes, and aframe18 had no top-level completed gen.json.
