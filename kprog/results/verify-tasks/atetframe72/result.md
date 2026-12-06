704b3db24c — Preserve branch selectors for typed spill stores (production candidate, unlanded; saved and dropped).
Candidate B differs from atetframe66 and received one indexed refusal in atetframe70; this continuation performed zero generation, claims or loads.
First refusal: B290402, 56,311 processed instructions, reported stack depth 488; *(u64 *)(r10 -520) = r6.
P mapping: P0x1470, bl bpf_map_lookup_elem; BTF line 15191 matches the reconstructed source call macro. Direct emitted frame accesses reach fp-528; prior placement check reported 504 bytes.
Counts: Tetragon post-BZEDvA 0/1 -> 0/1 retained acceptances; Tetragon frame group 0/16 -> 0/16. Other applications: zero generation and loads.
Saved ten candidate commits and patches: /workspaces/kprog-raw/worktrees-saved/kprog-atetframe70-20261206T014745Z/. Worktree atetframe70 removed. HTTP PID 241359 stopped after exact command-line check. No running jobs.
Next: restore the saved chain in one fresh task worktree; inspect final spill/frame placement for fp-520/fp-528 at P0x1470 using retained MIR, reduce final frame usage while preserving typed pointer and selector storage, then generate and compare a changed B and load it once under the shared index. Land only on gain, then handle the other fifteen requests.
Blocker: candidate's final B exceeds the static frame bound; recorded with instruction and native mapping evidence. This step is complete.
