# x86 per-program census: scalar24 retained run

Receipt written 2026-12-03T06:11:06.449914+00:00. Raw run: `/workspaces/kprog-raw/verify-fix-scalar24-20261202`. Verification tool commit: `7af777daa2130dff6b77289e410a0e3e1cdbb473`. Baseline: `kprog/results/verify-baseline-20261202/` (88 accepted of 388 loads). This census contains 391 requests: 388 have recorded P, 387 generated B and received loader verdicts, one generation error, and three requests without P.

| Application | Baseline accepted / loaded | Census accepted / loaded | Refused | Generation errors | Without P |
|---|---:|---:|---:|---:|---:|
| bcc | 19 / 25 | 20 / 25 | 5 | 0 | 0 |
| cilium | 33 / 64 | 33 / 64 | 31 | 0 | 0 |
| katran | 0 / 1 | 1 / 1 | 0 | 0 | 0 |
| otel | 2 / 14 | 6 / 14 | 8 | 0 | 0 |
| tetragon | 17 / 117 | 19 / 116 | 97 | 1 | 1 |
| tracee | 17 / 167 | 17 / 167 | 150 | 0 | 2 |
| Total | 88 / 388 | 96 / 387 | 291 | 1 | 3 |

## Verdict transitions

Refused to accepted: otel `post-VDKo39`, otel `post-dvpaJS`, otel `post-xJn0TD`, otel `post-zTl1tu`, tetragon `post-FxkVRC`, tetragon `post-pealie`, bcc `post-ISfYZl`, bcc `post-MYuEid`, bcc `post-pE4Jx8`, katran `post-nviD7W`.

Accepted to refused: bcc `post-12BpXc`, bcc `post-hrK7nx`.

Tetragon `post-JnVyYp` was refused in the baseline and ended with a generation error in this run. Every other request keeps its baseline status.

## BCC diagnosis

`post-12BpXc` and `post-hrK7nx`: refused at B193, `BPF program is too large. Processed 16777217 insn`; the logged limit is 16777216. Both B objects were generated from `f129a8da515bdf01bbcb2f4152a954af43691d02`. Each log records 838229 total states, peak 1169, max states per instruction 91, and stack depth 48.

At B179–189 the checker derives a stack-arena pointer difference as an unconstrained scalar and branches over auxiliary cell metadata. B193 clears a metadata spill. B215 computes another arena-pointer difference; the B216 back-edge returns to B65, where the loop induction value increments. The failure occurs during repeated traversal of this loop. The short register/branch excerpts are in `diagnosis.txt`.

The exact regression-introducing commit is pending. The source-history interval starts after the baseline source recorded in its README, `58195ec653`, and ends at `f129a8da51`; changes to scalar stack-cell retention, stack-offset representation and packed tag storage occur in this interval. This receipt records the checker cause and observed generation commit. A historical bisect and a fix-forward load remain next.

## Tetragon generation diagnosis

`post-JnVyYp`: source at generation start `e9525c29a56a53fb0bdc2f2440e37934c068417e`, source at end `f6aea9a5de66512e6fb46b5ce9ac6968540b8562`, attempt 2, elapsed 5918.8 s. `llc-18 -O1 -march=bpf -mcpu=v4 -bpf-stack-size=4096 -start-before=prologepilog -filetype=obj` exits 1 on `trusted_x86.bpf.packed.mir`, reporting `Looks like the BPF stack limit is exceeded`. This is compiler object-emission failure; this request has no loader verdict in this census. Its complete generation record is retained in `generation.jsonl`; `diagnosis.txt` retains the exact command and first backend diagnostic.

## Evidence and continuation

`verdicts.tsv` lists all 391 requests, baseline/current statuses, exact first checker error, B index, processed instructions, source start/end commits, generation/loader paths, and generated B SHA-256. `generation.jsonl` preserves every gen.json including attempts and source/tool identities. `groups.md` groups all 291 refusals by first error and application. `counts.tsv` contains the application counts.

The one-line summaries were extracted first with `/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py`; full output is retained at `/workspaces/kprog-raw/xcensus2/vlog-summary.tsv`. Each status comes from the loader JSON. No retained B was loaded again for this receipt.

Next: bisect only `post-12BpXc` and `post-hrK7nx` between `58195ec653` and `f129a8da51`, using newly generated B in a fresh task worktree and the per-program loader. Start with `diagnosis.txt`, the two rows in `verdicts.tsv`, and changes to `kprog/x86/x86_sim_local_bpf.h`, `kprog/x86/micro-prog/x86_abi.py`, `kprog/x86/packet_bounds_ir.cpp`, and the paired generator. Keep each historical source patch and tool binary identity with its verdict. Then implement the corresponding fix forward and check all 25 BCC programs once on newly generated B. The generation frame problem for `post-JnVyYp` has its recorded cause and can be assigned separately.
