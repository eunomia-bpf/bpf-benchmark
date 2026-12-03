# X86 jump and loop refusal closure

Inspection at e9d0bfd40b used the retained per-program records; this task changed
zero production lines and ran zero generation, verification or timing jobs.
Raw inspection evidence: `/workspaces/kprog-raw/xjumps/evidence.json` and `audit.log`.

The original baseline at 5645855f3c names two jump/loop refusals:

| Application | Program | Original baseline | Retained rotate run |
| --- | --- | --- | --- |
| OTel | perf_go_labels (post-VDKo39) | infinite loop at B insn 1388 | accepted |
| Tetragon | execve_map_update (post-FxkVRC) | sequence of 65537 jumps too complex | accepted |

The rotate run is recorded by e2bca3af99ade7822703928834fe928e5c8c7174 in
`kprog/results/verify-fix-20261202/vfsmall17/rotate/`. Its source.txt records
base a300e846a512c120e3d8d16023455567517ceb8d; applied.patch records the change.
The verification tool is 270188eed92fbcc3152e253a90ba61b86371f2b1.
The retained accepted logs report 127373 processed instructions for perf_go_labels
and 2162871 for execve_map_update. programs.tsv has 388 programs, zero remaining
jump/loop refusal diagnostics and no lost acceptance (all-lost.json is empty).
perf_go_labels was already accepted before the rotate change; execve_map_update
changed from refused to accepted in that run.

Historical application counts from that run's counts.tsv:

| Application | Before | After | Programs |
| --- | ---: | ---: | ---: |
| OTel | 7 | 7 | 14 |
| Tracee | 17 | 17 | 167 |
| Tetragon | 17 | 18 | 117 |
| BCC | 21 | 21 | 25 |
| Cilium | 33 | 33 | 64 |
| Katran | 0 | 0 | 1 |
| Total | 95 | 96 | 388 |

Later, vfscalar21 records perf_go_labels at e38ac0620c refused because the
bpf_probe_read_user length register R2 has a negative minimum. That separate
helper-argument problem belongs to the existing xgolabels task. These historical
counts describe the rotate run; current-master application counts belong to the
coordinator census. The jump/loop task has no remaining generator change to land.
The unmodified xjumps worktree was dropped after this inspection.
