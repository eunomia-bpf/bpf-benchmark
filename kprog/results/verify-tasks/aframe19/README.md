# aframe19: mixed-source copy diagnosis and four inherited loads

Retained named acceptance: Tetragon 0/33 -> 0/33; Tracee 1/16 -> 1/16.
Four newly generated inherited B files were loaded once in the existing
aframe14 Spark guest. All four remain refused. No production change landed.
The accepted predecessor request post-NseALb remains in the retained count.
Application-wide counts come from the coordinator census.

Loaded generator commit: 13f85224a129f6fa98674ac106ba3cf37ad5d07b.
Verification-tool commit: c6db3ef927932077af2c9cbe7b9507c483d222f9.
The four attempt-1 records include source_commit_end equal to source_commit.
The original packer selected only top-level gen.json. pack-inherited.py under
/workspaces/kprog-raw/aframe19 selected the completed attempt-1 files and
recorded their generation records and B SHA-256 values in the batch manifest.
The existing aframe15 laptop sent/received markers preserve single loads.

| Request | Baseline refusal | New refusal | Processed instructions |
| --- | --- | --- | --- |
| post-7Jk1zZ | B1172, fp-800, size 8 | B486686, fp-520, size 4 | 1212 |
| post-BZEDvA | B1172, fp-800, size 8 | B486686, fp-520, size 4 | 1212 |
| post-HE6rjy | B1172, fp-800, size 8 | B486686, fp-520, size 4 | 1212 |
| post-JJoagQ | B1052, fp-720, size 8 | B486364, fp-520, size 4 | 1111 |

Each new refusal is a scalar zero store through R10. The short refusal
windows and original compressed logs are retained here. Each log was first
summarized with vlog.py. No timing run was performed.

## Completed diagnosis

The active aframe18 candidate is 8b729a416e34808a5619e911e331715d8b99d237.
On post-3JT6pR, P+0x794 copies 8 bytes from {-240, external} to stack -216.
The incoming stack pointer map says -240:False, and the external alternative
also has False pointer provenance, matching collect_layout.load's treatment.
The mixed-source helper-copy branch at arm64_abi.py lines 439-440 instead
sets saved[-216]=None unconditionally. P+0x798 loads that unknown into x22;
P+0x7ac shifts it and P+0x7b8 reads through unknown x2. The direct stack-only
path retains saved[-216]=False. joined-flow.json preserves both paths.

The same loss appears at P+0x900: the mixed source {-248, external} copies
to -176 while incoming pointers[-248]=False; P+0x904 loads alias None and
P+0x914 preserves None. P+0x95c later reloads x2 from -176. The loop through
P+0x93c, P+0x944 and P+0x94c additionally reaches x2=None, ghost=True at
P+0x998. payload-flow.json records that progression. The payload origin
through the loop still needs transfer analysis; this receipt does not claim
that fixing the two copies alone determines the final layout or acceptance.
No P-side defect is established.

## Next step

Preserve the active aframe18 generation and worktree until its deadline,
2026-12-03T10:36:13Z. No new aframe18 B was ready at the checkpoint.
The inherited aframe13 post-3JT6pR attempt-1 and aframe14 post-7d0EC6
attempt-1 record timeout 7200 s; their parent generation continues its
existing retry. Do not start duplicate generation.

Implement a sound join of copied pointer values for finite source
alternatives in arm64_abi.py instead of assigning None to every copied word.
Preserve unknown and partial pointer copies. Begin with the two traced
8-byte copies and inspect the loop's payload transfer at P+0x93c.
Use a new candidate identity for any production edit; existing aframe18
generation records belong to its retained source identity. Generate changed
B for post-3JT6pR and post-7d0EC6, load each once, and land only on a named
gain with no accepted loss. Continue loading newly completed inherited B via
the existing aframe14 Spark guest and sent/received markers.
