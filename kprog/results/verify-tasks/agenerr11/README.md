# Finite arm64 comparison expansion: per-program verification

Candidate source: `1a3452e97fa06d40ed9b2e76db3b12f9cb971c0c`. Verification source: `c65d03ba6587a59916d4e33853e8757c12664b10`.
The three named Tracee requests generated successfully. `bsame.py` classified all three bytecode programs as different from their latest retained programs. The verdict index reserved each program and recorded one stock-checker load per distinct bytecode program.

| Application | Named requests | Accepted before | Accepted candidate | Refused candidate |
| --- | ---: | ---: | ---: | ---: |
| Tracee | 3 | 0 | 0 | 3 |

| Request | Refusal B index | Processed instructions | Stack frame bytes | B instructions before/candidate | Backward jumps before/candidate |
| --- | ---: | ---: | ---: | --- | --- |
| post-BYpc61 | 20508 | 16777217 | 384+0 | 23834 / 25756 | 473 / 458 |
| post-JKA8lH | 20508 | 16777217 | 384+0 | 23834 / 25756 | 473 / 458 |
| post-xKDiTz | 22503 | 16777217 | 368+0 | 28474 / 30053 | 620 / 527 |

The standard checker stopped each candidate at its processing limit. At B20508 the bytecode loads a 64-bit stack value from frame offset -256 before an equality branch. At B22503 it increments a 32-bit value; the following block masks it to 12 bits and branches backward. `refusal-evidence.json` retains the checker instruction windows and emitted control-flow windows. `source-lines.json` maps these points to the arm64 load and immediate-add operations through the retained BTF line records. The candidate changed the emitted CFG; these observations do not establish complete expansion of the selected loop. Generated C and frontend bitcode referenced by artifacts.json had already been removed.

Initial packages used the receipt directory for bytecode while metadata referenced the original generation directory. Those three attempts ended at file open with ENOENT before a checker load. Corrected packages include the original bytecode paths; the same existing claims covered the first actual loads. Raw attempts, manifests, hashes and guest identities are retained under `/workspaces/kprog-raw/agenerr11/`. Corrected results are in `results/agenerr11-002/` and `results/agenerr11-003/`. Earlier verdicts remain associated with their earlier bytecode.

Candidate `1a3452e97f` (+55/-13 production lines; +2 freeze rows) has no named-request acceptance gain and was not landed. Its existing 12/12 structural checks remain in `/workspaces/kprog-raw/agenerr10/structure-checks.json`. The saved worktree is `/workspaces/kprog-raw/worktrees-saved/kprog-agenerr10-20261205T092135Z`; the worktree was removed with `wt.sh drop agenerr10`. This receipt changes no production code.
