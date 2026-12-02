# Verification counts over time, x86-64 and arm64 (coordinator, 2026-12-02 20:xxZ)

Operator 2026-12-02 (verbatim): "我们所有x86/arm验证数据为啥这么久没有增长? 分析所有历史". Numbers are copied from the receipts named in each row; nothing was re-measured for this table.

## arm64 (stock verifier, arm64 kprog kernel)

| date | source | accepted |
|---|---|---|
| 2026-11-27 | arm64-checked-corpus-20261127 (whole-app runs, partial request sets) | BCC 11/23, Tetragon 10/85, Tracee 2/11, Cilium 3/17, OTel 1/8 |
| 2026-12-01 | arm64-check6-20261201 (check 6, whole-app runs) | 138 of 347 verdicts; refusals 189 B-side, 19 P-side, 1 unknown |
| 2026-12-02 | verify-baseline-arm64-20261202 (per program, B at d046ba65a7) | BCC 22/23, Cilium 10/27, Katran 1/1, OTel 4/6, Tetragon 49/114; Tracee running |

arm64 generator history: last arm64 B commits 2026-12-01 (284813eb21, cd0271f278, 8ef825517f, 0f7d982d46 B frame of tetragon event_execve 1024 -> 480 bytes offline, 1f2d9b3d8a, f3b0559cce); 2f2cf99516 (2026-12-01) restored the arm64 simulator stack storage and cell selection of before 0f7d982d46. No arm64 generator commit since. On 2026-12-02 the arm64 work was the per-program tool (444e260b4c, 97df5ed6a4, 37bdb5690b, 4cf8d95394, 329f9317d2) and its baseline under TCG on four lab CPUs; no arm64 fix task was dispatched. Largest arm64 refusal groups now: Tetragon 33 "invalid write to stack" (B frame size), 16 "map_value with unbounded min", 16 "sequence of jumps is too complex"; Cilium 12 store-form refusals, 4 "offset is outside of the packet".

## x86-64 (stock verifier, x86 kprog kernel)

| date | source | accepted / 388 |
|---|---|---|
| 2026-12-01 | x86-verify-20261201 runs (B recorded by the runs) | 92 (control 388/388 verdicts equal) |
| 2026-12-02 01:2xZ | verify-baseline-20261202 (per program, B at HEAD 13fc4267d6) | 88 (OTel 2 against 6 in run c4c0275fa3) |
| 2026-12-02 08:44Z | 5c35163f38 result-only helper forms | 93 |
| 2026-12-02 12:51Z | 66570b3f89 guarded scalar ranges through pointer-typed PHIs | 94 |
| 2026-12-02 16:48Z | 8991e944c9 verification tool replays the guest kernel version | 95 |
| 2026-12-02 19:44Z | e2bca3af99 loop exit branches first (execve_map_update) | 96 |

Per app at 96: OTel 7/14, Tracee 17/167, Tetragon 18/117, BCC 21/25, Cilium 33/64, Katran 0/1.

Recorded P-side (P itself reads kernel memory the stock verifier types as scalar; P is frozen): 13 Cilium jiffies_64 sites, 7 + 6 bpf_get_current_task-result reads, 43 scalar-helper dereferences, 10 raw-address reads, 1 lkm_seeker_proc_tail: 94 programs (vfscalar8, vfsmall7, vfsmall12, vfmin5, vfscalar13). Of 292 refusals the rest are B-side generator classes or still being classified.

## Where the time went on 2026-12-02

- Each x86 generator change is checked on its affected programs, its application and all 388 programs inside one exclusive generator window; windows ran 1-2 hours and are serialized.
- About 15 x86 trials (vfscalar9-vfscalar19, vfsmall5-vfsmall17) were checked and restored without an acceptance gain; four were committed (above).
- Lab stopped three times (02:48Z, 05:34Z hangs; 13:21Z reset; incident spark-manage 122c8530), about 5.5 hours; the laptop slept about 5 hours (04:50-08:15Z, 14:50-16:40Z) while the Codex tasks ran on it.
- The Codex service content filter stopped tasks more than 20 times.
- Coordination faults of the coordinator: a private-source-copy rule that broke the one-tree rule, a lock design that let whole batches and stopped processes hold the shared lock, windows run on two CPUs.
