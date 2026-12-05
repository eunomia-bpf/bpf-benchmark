# Arm64 range candidate verdicts

The two representative requests at source ac770445f014da60c78ac4fdb606ef88033d219a were each loaded once by arange73 and refused. This step collected each result archive once, checked its identities with arange73/collect.py, and durably indexed both verdicts. It performed no generation or guest load. The generation, comparison, submission and worktree cleanup in arange73 have completed.

| Request suffix | Application | Comparison against arange70 B | Verdict | First refusal B | Processed |
| --- | --- | --- | --- | --- | --- |
| post-3JT6pR | Tetragon | different | refused | 176746 | 16,777,217 |
| post-7d0EC6 | Tetragon | different | refused | 176746 | 16,777,217 |

Each claim was reserved before its first load; each collection recorded the refusal and released its claim. The comparison used executable B identity through bsame.py. Both loads used verification source c65d03ba6587a59916d4e33853e8757c12664b10. Their guest identity files record the expected image, input archive, verified members, and verify-b identity. The six candidate commits remain saved under arange73/candidate-commits.txt and its saved worktree archive. No production change landed because the representatives gained zero acceptances.

| Application cohort | Before accepted / total | After accepted / total |
| --- | --- | --- |
| Tetragon | 0 / 15 | 0 / 15 |
| Tracee | 0 / 6 | 0 / 6 |

The measured stopping condition is the cumulative processing limit: 16,777,217 processed against 16,777,216. Both logs record max_states_per_insn=33, total_states=447016, peak_states=600829 and stack depth 440+0. Their terminal instruction is `176746: (16) if w5 == 0x0 goto pc+26`, preceded by `w5 = w4; w5 |= w2`, with R2=R4=R5=0. BTF line mapping for each B places it at generated trusted_arm64.bpf.c:7045, the operation `ARM64_OP_LDP` loading ARM64_X25 and ARM64_X2 from ARM64_SP with immediate 136. The BTF mapping identifies the terminal operation; the cumulative state contribution by source operation is not measured by these terminal logs.

Exact next step: run one arm64 full-state diagnostic for post-3JT6pR B at ac770445f0 using the agenerr21 capture/analysis path, retained alongside its existing indexed refusal. Map its most frequently visited conditional instructions and predecessor edges back to source before selecting the next semantics-preserving lowering change. This step requires no new ordinary verdict load. The nineteen remaining cohort requests were not generated because the representative candidate did not gain.

Evidence: verdicts.json records both source identities, B/log SHA-256 values, indexed verdicts, BTF mappings and terminal log evidence. Full archives, B, logs and completed pipeline records remain in /workspaces/kprog-raw/arange73/. The summary and mapping scripts are retained here and in /workspaces/kprog-raw/arange74/. No jobs from this step remain running; no worktree was needed for verdict collection. The bounded collection step is complete; the remaining acceptance issue is the measured processing limit.
