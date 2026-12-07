atetframe310: native word-copy lowering across alignment padding.

Production commits (candidate source):
9815b3f041 Preserve the invariant native word-copy bound at comparisons (restores b6576fdb1a on current master).
4007a95e093f359425e4ed0173490465184408af Recognize alignment padding before native word-copy loops.
Design: faithful ISA interpreter specialized to P, without inserted runtime checks.
P0x19b0 initializes W9, P0x19b4 is a NOP, and P0x19b8 begins the word-copy loop. Recognition now includes alignment padding while retaining contiguous addresses and single-entry requirements. Native W wrapping, ordered accesses, architectural registers and compare flags keep their representation. Both copy loops use the existing invariant-bound ALU-copy lowering.

Prior B at b6576fdb1a: refused, 16,777,217 processed, first refusal B75235 / P0x1968, stack 472 B; most-visited B13542 / P0x19b8, 241 visits. This task loads that B zero times. Its verdict remains indexed by atetframe306.
Eight focused semantic suites pass, including four word-copy tests and 32,776 ordered-overlap/register/flag cases. Generation captures two recognized native-counter sites.

State: generation in progress.
Generation PID 1439157; preparation PID 1439945. Preparation compares the generated B with the b6576fdb1a B using bsame.py, checks the frame and consults vindex before a first load. Each generation process has a 6 GiB limit; the Spark guest has 16 GiB outside that limit.
Verification-tool source: 4007a95e093f359425e4ed0173490465184408af (kprog/verify/verify_guest.py).

Named application counts (accepted/total): BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0. Application-wide counts belong to the coordinator census.
Exact next step: Read prepare.done or prepare.error, then spark-relay/res/atetframe310-1.out and .rc and atetframe310-001-result.tar.gz. The completion job collects/indexes that first verdict, maps the first refusal and most-visited loop, lands only on acceptance, otherwise saves and drops the candidate worktree. If completion records an error, resume its incomplete step without reloading indexed B.
Raw outputs: /workspaces/kprog-raw/atetframe310/. Transfer endpoint: http://10.42.1.20:57310/.
Completion PID 1441466, deadline 2026-12-07T11:09:52.940243+00:00.
