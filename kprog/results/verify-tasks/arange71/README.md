# Arm64 copy-tail candidate verdicts

Generation and comparison from arange70 completed with exit codes 0 and 0 at 2026-12-05T20:55:59Z. Both named requests produced different B under bsame.py. Candidate source: 8acba9bb2b1f10ee31338d2d7bf7767f5966e922. Both had a 440-byte entry frame, a 24-byte helper frame and a 480-byte rounded call chain.

Submitted arange70/submit.py once. Each request received claim exit 1 (reserved), then one load in a 16 GiB KVM guest, on Spark1 and Spark2 respectively. Both guests returned results, their archive identities and checksums were checked by collect.py, and their refusals were added to the verdict index under the original arange70 claims. The packaged verify_guest.py SHA-256 is 5f2243a444c04d8624817d02b8d9ebf654d03d5c41fafe189857874c2f9601e7; the exact input and guest identities are retained. Generation used the 6 GiB process limit; guest loads ran outside it.

| Request | B source commit | Verdict | First refusal instruction | Processed instructions | Limit |
| --- | --- | --- | --- | --- | --- |
| post-3JT6pR | 8acba9bb2b | refused | B178031 | 7,915,053 | 65,537 jumps |
| post-7d0EC6 | 8acba9bb2b | refused | B178031 | 7,915,053 | 65,537 jumps |

B at 53223f8bc4 remains recorded as refused for both requests at B178031 after 7,915,077 processed instructions (arange70 receipt). B at 8acba9bb2b has its own refusal above. instruction-evidence.json preserves the measured instructions, indexed verdicts, source identities and log paths; verdict-evidence.tar.gz preserves the compressed checker logs, guest outputs and identities. The logs were summarized with the standard compact log reader. No request with a retained acceptance was generated or loaded.

| Application cohort | Before accepted / total | After accepted / total |
| --- | --- | --- |
| Tetragon | 0 / 15 | 0 / 15 |
| Tracee | 0 / 6 | 0 / 6 |

The candidate gained no acceptance and was not landed. wt.sh drop arange68 saved the candidate stack and removed its worktree at 20:59:13Z, before the approximately 23:08Z expiry. Saved patches: /workspaces/kprog-raw/worktrees-saved/kprog-arange68-20261205T205913Z/. Candidate commits remain in the repository object store. Transfer server PID 219763 was stopped after its command line was checked. The Spark workers completed their uploaded jobs; no background work remains for this step.

The measured cause is the jump-sequence limit at B178031. The next compiler task should start from the saved candidate stack, map the recorded instruction to the corresponding source loop, and make a semantics-preserving lowering change for that measured loop. It should generate only post-3JT6pR and post-7d0EC6, compare each B with this receipt's retained B, and load each different, newly reserved B once. The nineteen other refused cohort requests remain for generation only after a named-request gain is landed.
