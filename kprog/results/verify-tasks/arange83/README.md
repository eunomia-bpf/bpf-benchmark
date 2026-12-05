# Arm64 range candidate verdicts

Candidate `e1180741c0e6539dd5b18fcab59acde3cc715c91` completed generation, comparison and submission with exit status 0 for both representatives. `completion.json` reports no gain and a completed save/drop at 2026-12-05T22:57:23Z. The saved stack is `/workspaces/kprog-raw/worktrees-saved/kprog-arange82-20261205T225723Z`; its nine commit hashes remain in `/workspaces/kprog-raw/arange82/candidate-commits.txt`. The candidate is outside the recorded origin/master history.

| Request suffix | Application | Comparison to arange79 B | Indexed verdict | Processed | First refusal index |
| --- | --- | --- | --- | ---: | --- |
| post-3JT6pR | Tetragon | different | refused | 16,777,217 | B193005 |
| post-7d0EC6 | Tetragon | different | refused | 16,777,217 | B193005 |

Each predecessor claim returned reserved (exit 1), each changed B received one ordinary load, and both verdicts were added to the index. The collection logs report the corresponding refusal. `verdicts.json` retains full request ids, keys, generation commit, object and context locations, indexed timestamps and log locations. The loading verification source is `c65d03ba6587a59916d4e33853e8757c12664b10`; its verify_guest.py hash matches both transfer identities at the candidate. This receipt reads those retained results with zero generation and zero loads.

Both checker logs end at the processing limit. B193005 is `r1 = *(u64 *)(r2 + 0)` in `ARM64_SIM_BPF_CALL_bpf_probe_read_user()` at generated source line 8483. The preceding state names R2 as the 8-byte `kprog_unspec` map value; B193004 stores one byte at simulated-stack offset 50. BTF also places the following instructions in the same helper lowering. `instruction-evidence.json` records the instruction bytes, BTF mapping and surrounding source locations from the retained candidate object. The final instruction identifies the limit endpoint; a histogram is needed to identify the dominant source of state growth.

The static frame comparison reports 24-byte helper and 424-byte entry frames, rounded chain 480 bytes. The checker reports stack depth 416+0. Both measurements stay with these programs.

Cohort acceptance counts remain Tetragon 0/15 to 0/15 and Tracee 0/6 to 0/6. The two representatives remain 0/2 to 0/2. The nineteen other requests retain their existing records; this step generated and loaded none of them.

Next step: run one separate state-log diagnostic of the retained e1180741c0 post-3JT6pR B with the arange82/agenerr21 capture path, preserving both indexed refusals. Histogram instruction visits and map the dominant instruction before choosing the next lowering change. When implementation is needed, restore the saved nine-commit stack in a fresh task worktree. There are no running jobs or infrastructure blockers for this completed collection step.
