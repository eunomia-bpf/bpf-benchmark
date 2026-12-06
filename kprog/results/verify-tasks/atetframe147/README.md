# Complete-cell tag-pair verdicts

The two objects generated at 495df45c234c69a6804a1d0664f36e8d4c354aa0 were different from their retained objects according to bsame.py. Both claims were reserved for their first loads. The completed Spark archive was collected and its two refusals were added to the shared index. This task performed zero additional loads. Generation, preparation and frame-analysis exit codes are all zero. The loads used kprog/verify commit c65d03ba6587a59916d4e33853e8757c12664b10.

| Application / request | Candidate verdict | Instruction evidence | Frame, previous candidate → 495df45c23 |
| --- | --- | --- | --- |
| Tetragon / post-BZEDvA | refused; processed 589 | B348 writes R0 at frame offset −584; P0x4c `ldur w23, [x22, #63]` | 656 → 648 bytes |
| Tracee / post-TNNfTY | refused; processed 1794 | B4676 loads a byte through scalar-zero R3; P0x3bc `ldrsb x10, [x10]`, after P0x3b4 `ldr x10, [sp, #96]` | 372 → 368 bytes |

Tetragon has 19 default frame objects totaling 176 bytes and 59 spill slots totaling 472 bytes. Its first access beyond 512 bytes is the refused store at B348. The complete-cell tag representation therefore still leaves an oversized frame.

Tracee has 19 default frame objects totaling 184 bytes and 23 spill slots totaling 184 bytes. B4623 extracts a tag with range 6..15. B4626 narrows it to 6..9. At B4628–4630 the checker traverses a variable-shift membership test with a zero result and follows the architectural scalar payload read at B4994. B4633 reloads the tag, and arithmetic normalization at B4637–4642 produces a 0..15 abstract interval. B4644–4645 then reaches tag 4 (STACK) and assigns scalar zero to R3 before the refused byte load. These are recorded checker states, with the path retained in tracee-path.txt. The source tag-normalization expression maps the two saved scalar tags to zero and preserves other tags; its interval information is lost in the arithmetic lowering.

Named retained counts stay Tetragon 0/1 → 0/1, Tracee 1/1 → 1/1; BCC, Cilium, Katran and OTel each 0/0 → 0/0. Tracee's accepted original master object keeps its verdict. Both candidate refusals remain attached to their own objects and source commit.

The landing condition was not met. No production change landed. The atetframe139 worktree, including candidate 495df45c23, was saved to `/workspaces/kprog-raw/worktrees-saved/kprog-atetframe139-20261206T090519Z` and removed. A fresh atetframe147 worktree at 1ac77ec2bf was used to relate these paths to current source; it received no production edits and was saved and removed after diagnosis.

Exact next step: preserve the existing saved-tag normalization and membership decisions with scalar comparisons whose branch constraints remain visible through LLVM lowering; check all byte tag values against the existing expression. Separately shorten the live ranges of the measured Tetragon spills so the frame fits 512 bytes. Generate only the two named changed candidates, compare with their retained objects, claim and load each different object once, and land only with the named gain and changed Tracee acceptance. Native payloads and genuine semantic refusals stay as represented by P.

Raw outputs: `/workspaces/kprog-raw/atetframe145/` (generation and Spark results) and `/workspaces/kprog-raw/atetframe147/` (instruction mapping). No background generation or guest job remains for this step.

Current-source diagnostic worktree saved at /workspaces/kprog-raw/worktrees-saved/kprog-atetframe147-20261206T090810Z.
