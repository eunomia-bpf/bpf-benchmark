# xframe182: first verdict for the xframe181 candidate

Completed 2026-12-07. Request post-0s9h2j was generated at unlanded
4fac9fcf36103c67eb974ce9b5b3802fafacb574 in 5,832.0 seconds. Generation
completed under the 6 GiB process limit. The inherited driver recorded a
layout of 840 bytes, a rounded frame of 864 bytes and 1,114,271 instruction
slots, then stopped before a claim or checker load. This task completed
that missing first-verdict step outside the generation memory limit.

The inherited executable comparison with the retained xframe178 B was
`different`. One claim returned reserved (exit 1), one checker load refused,
and add returned 0. The load result and indexed verdict are retained here.
No generation, comparison, claim or load was repeated. The verification
source commit is 42fcceacadeccb063f960d8a1beeaca6b036c403; the actual shared
launcher checkout was 2abb128280c7e14344369cebc456de8f0aa14781. The recorded
verification source hashes match between the task and shared checkouts.

The first refusal is B1, `invalid write to stack R10 off=-824 size=8`,
after 2 processed instructions. B0 sets R0 to zero; B1 stores that zero
into compiler-private frame storage. BTF maps this to the generated function
declaration at line 80, before a native P operation, so P mapping is
compiler frame initialization rather than a native instruction address.
The three recorded frame-layout alternatives were 1088, 1088 and 840 bytes.
`instruction-evidence.json` records the instruction encoding and source.

The earlier B at 40253dc30837ee200dee43b745f01025e3b784ac remains refused
at B336894 / P0x3e7 after 416 processed instructions, with a 440-byte frame.
The earlier retained B remains refused at B61083 / P0x2d8 after 74,539.
Each observation stays attached to its own B and generating commit.

| Application | Named before | Named after | Application before | Application after |
| --- | ---: | ---: | ---: | ---: |
| Tetragon | 0/33 | 0/33 | 68/116 | 68/116 |
| Tracee | 0/19 | 0/19 | 132/165 | 132/165 |

Counts use the supplied snapshot; this task adds one refusal and runs no
census. Other named requests retain their existing verdicts.

Candidate commits d85a0b9e57 and 4fac9fcf36 gained no named acceptance and
remain unlanded. The xframe181 worktree was saved and dropped at
/workspaces/kprog-raw/worktrees-saved/kprog-xframe181-20261207T094442Z.
Raw B, logs and metadata remain on persistent storage. Consumed compiler
intermediates under /var/tmp/kprog-tmp/xframe181 were removed after their
JSON reports and logs were preserved. `cleanup.json` records the paths.

Exact next step: in a new task worktree, inspect the compiler-private frame
allocation for post-0s9h2j and reduce its extent to at most 512 bytes while
preserving zero initialization, native scalar values and typed spill
lifetimes. Generate from that worktree, compare with this retained B,
claim and load a changed B once. Preserve the scalar representation at
P0x3e7. The measured cause and instruction evidence complete this step.
No background jobs remain. Blocker to landing: the candidate is refused
at compiler-frame initialization.
