# arm64 loop-exit ordering: per-program outcomes

Run: aloopexit, 2026-12-03 01:03-01:12 UTC. Reviewed at 01:17 UTC.
Source checkout: `702e2886de383b1068b2e29d31bf9af893df08f9` plus
`candidate-final.patch`. This checkout includes `c14f4a5747`.
The candidate applies the existing B backend loop-exit branch ordering to arm64:
it inverts the conditional and swaps its two destinations, preserving CFG edges.
It follows the design's verification step: the service specializes the faithful
interpreter to P, compiles B, and submits B to the stock verifier.

The 16 affected Tetragon requests had 0 accepted and 16 jump-sequence-complexity
refusals in the retained baseline. Newly generated B produced 0 accepted:
14 range-information refusals, 1 instruction-analysis-limit refusal, and 1
ENOSPC load result. The ENOSPC result has no final safety verdict in its log.
The raw runner recorded all 16 as refused (exit 2); the outcome column preserves
the distinction between the kernel diagnostic and the runner status.

| Scope | Baseline accepted | Candidate accepted | Candidate coverage |
| --- | ---: | ---: | --- |
| Tetragon affected requests | 0/16 | 0/16 | 16/16 |
| Tetragon whole application | 49/114 | unmeasured | 16/114 |

The retained application baseline is reproduced in `baseline.tsv`.
The other 98 application requests were listed for generation; this candidate
was loaded only for the affected 16. Four identical-input groups generated B;
twelve requests reused their group's B, as recorded in `aliases.jsonl` and
`remaining-causes.json`. Each of the 16 requests has its own load record.
Every record carries the generated B SHA-256, loop-exit change count, baseline
error, and observed outcome. Raw inputs, B objects, batch archives, generation
logs, guest logs, and all original records remain in
`/workspaces/kprog-raw/aloopexit/`.

`kprog/verify` checkout used for orchestration:
`702e2886de383b1068b2e29d31bf9af893df08f9`.
The guest runner's last source commit is
`8991e944c9c63730bac0b60e84d43ad8ffc7a415`; its loaded SHA-256 is recorded in
`verify-tool.txt` and the four guest identities.
The loaded existing verify-b binary has SHA-256
`9e2a2f824b3663bab7ceb995fb6ee0817862ff8cc9a4e8172a2d8ecb537d044e`.
Its original build source commit is not established by this task.
A newer utility built locally from this checkout was left unused by the
existing batch pipeline; its SHA-256 is
`3f6f5697d60044a7aeefc7112d588ad3683fb0194050c7e54616c12ef18c7b8c`.
That checkout contains the log-capacity wrapper from
`270188eed92fbcc3152e253a90ba61b86371f2b1`.
The guest image, native-link and guest runner identities are included alongside
the verdicts. This receipt reports the existing loads and makes no new load.

Remaining causes are recorded per request in `remaining-causes.tsv`:

- The 14 range-information records reach an existing 32-bit bounds comparison,
  then recompute an index from a full-width value. At the rejected access the
  checker reports an index upper bound of `0xfffffffc`. A follow-up compiler
  task can preserve the same truncated scalar in the bounds test and index.
- `post-Z9ztjU` reaches 16777217 analyzed instructions (limit 16777216).
- `post-EeZd6b` returns ENOSPC after reporting 2949715 analyzed instructions.
  A follow-up verification-tool task can establish the complete verdict with
  the current log-capacity utility and its required tool-change control.

Acceptance gain is zero, so the production candidate was saved and the task
worktree dropped. Its saved state is
`/workspaces/kprog-raw/worktrees-saved/kprog-aloopexit-20261203T011703Z/`.
This receipt is the only landed change from the task. Application-wide and
all-program candidate checks remain unrun. Performance remains frozen.
