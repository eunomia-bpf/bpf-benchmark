# Indexed-read frame investigation

The assigned request remains refused. Named-program acceptance for Tracee is
0/1 before and 0/1 after the auxiliary-frame candidate. Production lines landed:
0. One new B was generated and received one stock-verifier load. Full-application
counts remain the coordinator census's responsibility.

| Request | Run | Verdict | First refusal | B instruction | Processed instructions | Direct frame bytes |
|---|---|---|---|---:|---:|---:|
| post-fsr1yA | xindexed/indexed3 | refused | stack write at -520, size 8 | 153 | 144 | 552 |
| post-fsr1yA | xidxframe/gen | refused | stack write at -536, size 8 | 158 | 149 | 568 |

The historical run is retained under `/workspaces/kprog-raw/xindexed/indexed3`.
Its generator base and indexed-read patch are recorded in the xindexed receipt.
The new generator base is `694de620c9bb314224566dbc63c79e61fa249477`. The auxiliary-frame
candidate comes from the saved xfilterarg worktree, retaining the completed
candidate's O1 configuration. Its SHA-256 is
`41b38ad548894b5cc712e67be736d9425afc6f7020899c9f8980ee692aa4a229`. The stack write remains the first refusal.

## P-side instruction evidence

Native PC `0x166` calls the legacy current-task helper. Its stock prototype has
`RET_INTEGER` at `kernel/trace/bpf_trace.c:760-764`. P adds 44 at `0x16e`, tests
the sign at `0x172`/`0x175`, and directly reads four bytes at `0x177`. The sign
test supplies neither a readable-object type nor object bounds. This is an
independent P-side scalar-address read; the new B load stops at the earlier
stack write. `evidence.json` retains the matching original-P and proof-object
instruction windows and the stock prototype. Their relevant instruction bytes
match, and the complete proof-object hash matches the prior xindexed proof.
The submitted P and metadata hashes match the prior record.

The task completes its P-side recording condition. The frozen P requires an
authorized typed-access change before this read can satisfy the ordinary
checker. The generated-B frame issue also remains open. No candidate change
landed. The faithful-interpreter requirement in `kprog/docs/design.md`, under
“核心思想” and “编译流水线”, supplies this boundary.

## Checks and retained records

Five existing specialization checks and two existing loop-dataflow checks pass.
The latter cover finite stack-address alternatives and a growing offset.
Two dependency-setup generation attempts produced no B and no verifier load.
They are retained separately from the completed generation. The new generation
took 189.6 seconds. Timing paths and P were unchanged.

The loads used `kprog/verify` at `7af777daa2130dff6b77289e410a0e3e1cdbb473`.
Shared load-script hashes match before/after loading and match the task worktree.
The checker and kernel image were unchanged. B, P, metadata, candidate and
kernel-image hashes are recorded in `evidence.json`.
`logs.tar.gz` retains the generation receipts, the full verifier log, static
check outputs, tool hashes, setup-error records and the tested candidate.
Raw B objects and records remain under `/workspaces/kprog-raw/xidxframe/`.

`wt.sh drop xidxframe` preserved the candidate at
`/workspaces/kprog-raw/worktrees-saved/kprog-xidxframe-20261203T030423Z` and removed the task worktree.
