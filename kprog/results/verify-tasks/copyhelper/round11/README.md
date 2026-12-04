# Fixed numeric-iterator copy candidate

Candidate 5b5e1ac7e0678b4de6655cfbf2f6a05e83358e2a changes the shared copy primitive by 8 insertions and 3 deletions. It uses a fixed iterator extent and retains the native bound comparison before each byte read and write. It preserves the sequential byte prefix, first-zero exit, recovered-fault exit, overlap effects, returned count and last byte. The design sentence is kprog/docs/design.md:569-571. The candidate is committed in the detached task worktree and has not landed.

The prefix-semantics fixture passed 37,986 cases against a sequential recovered-byte reference on both ISA primitives. Three requests generated successfully. bsame.py found all three different from their most recent retained B, and vindex claims preceded the new loads. The candidate x86 post-O6Ccyo B is accepted after 2,008,864 processed instructions, stack 496. The candidate x86 post-LfbSoQ B is refused at B144555 after 16,777,217 processed instructions, stack 408; its last recorded instruction is r3 = r1. That is a processing-limit observation rather than a semantic defect established in P. Both actual x86 verdicts were added to the shared index.

The arm64 post-tOqwks first-load driver remains running under the existing lab TCG launcher. No arm64 result file exists at this receipt snapshot. Its claim stays reserved; the driver adds its eventual verdict automatically. Generation and x86 loads are complete. The task is incomplete: this candidate has no established named-request gain and has not met the landing condition.

The materialized source is candidate commit 5b5e1ac7e0. Generation ran immediately before that commit from base 4ba480d189 with candidate.patch applied. gen.py source_identity omits the shared formal header, so its original metadata reports an empty diff. candidate-source.json records the exact materialized commit and patch digest; original generation metadata is retained.

counts.tsv preserves round10's historical landed named-cohort observations: arm64 Tracee 2/28, arm64 Tetragon 0/2, x86 Tracee 2/9 and x86 Tetragon 0/2. These counts are unchanged because this candidate has not landed. They are historical cohort counts, not a new census. Every earlier B retains its own verdict.

Raw B, request rows, load contexts, logs, claims and drivers are under /workspaces/kprog-raw/copyhelper6/round11/. programs.tsv and observations.json identify them. verify-identity.json identifies the verification source and loader binaries. No timing run was performed.
