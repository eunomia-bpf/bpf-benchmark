# Tetragon frame candidate verdicts

B generated at `8630d602241f5616ae8f996d7c17a8b1ffee0b62` was refused for both representative requests. Generation and finish drivers returned 0. Each generated object differed from its retained object at `9ceb56e0ce` according to bsame.py; each claim was reserved and received one stock-checker load in atetframe61. This task read those indexed verdicts with zero regeneration and zero loads. The verification source commit was `c65d03ba6587a59916d4e33853e8757c12664b10`.

| Request suffix | Application | Accepted before → after | Processed instructions | First refusal B | Native P mapping |
| --- | --- | --- | ---: | ---: | --- |
| post-JJoagQ | tetragon | 0/1 → 0/1 | 162942 | 692728 | 0x3e0: `stur w8, [x22, #0x3f]` |
| post-BZEDvA | tetragon | 0/1 → 0/1 | 2775142 | 681589 | 0xf0: `cmp w23, #0x1` |

Tetragon representatives: 0/2 → 0/2. Named Tetragon frame group: 0/16 → 0/16; the other fourteen received zero generation and zero loads in this step. Other applications received zero generation and zero loads. These are cohort counts; the application-wide census is unchanged by this task.

For post-JJoagQ, B692726 reloads a stack cell containing scalar zero, B692727 adds 63, and B692728 attempts the native store through that scalar address. The checker reports `R1 invalid mem access 'scalar'`. The BTF source line is generated C line 3346, the ARM64 store operation using base X22 and value X8. The native proof object has the corresponding store at P 0x3e0.

For post-BZEDvA, B681589 shifts R2 left by 32 while R2 retains pointer type. The checker reports `R2 pointer arithmetic with <<= operator prohibited`. BTF maps it to generated C line 1084, the 32-bit X23 read for the arithmetic comparison. The adjacent source branch has P 0xf4 and the native proof object places `cmp w23, #0x1` at P 0xf0.

Earlier intermediate frame measurements were 504/512 B. The completed checker summaries report stack depths 464/488 B for these paths. Both indexed refusals remain attached to their generated B and source commit.

The inherited worktree at `8630d60224` was saved and dropped using wt.sh at 2026-12-06T00:45:55Z. Saved patches and status: `/workspaces/kprog-raw/worktrees-saved/kprog-atetframe60-20261206T004555Z`. The server PID 168935 was stopped after its exact command line matched the predecessor's server script. Generation PID 168476 and finish PID 168936 had exited. No jobs remain from this task.

Candidate commits retained in the saved worktree history:

- `901d3db252`: Reconstruct finite spill values along their defining branch paths.
- `8b924458dc`: Check finite spill reconstruction across branches and loops.
- `8630d60224`: Keep the machine-document terminator outside specialized blocks.

No production commit landed in this step. Raw logs, generated objects, contexts and comparisons remain under `/workspaces/kprog-raw/atetframe61/`; mapping evidence and native disassembly remain under `/workspaces/kprog-raw/atetframe62/`.

Next step: restore the saved candidate in a fresh task worktree and trace the static type of X22 at P 0x3e0 and X23 at P 0xf0 through the generated lowering. Preserve native semantics and obtain a changed candidate before any further comparison, claim or load. The two recorded type refusals block landing; there is no infrastructure blocker.
