# arm64 BCC context access at offset 8

Request `arm64_qemu_corpus_19700101_000002_938509/post-bjjUyD`, entry
`block_rq_insert`, contains the context read in native P. The frozen native
object has SHA-256 `8fd215ad0976568b569af923edb3a309fc1b752d202297c6dbc91bfe6412deef`.
`evidence.json` records the inspected source revision, verification-tool
revision, baseline load identity and input digests.

| Scope | Baseline accepted | After this task |
|---|---:|---|
| BCC, all requests with P | 22 / 23 | Baseline retained; no new load |
| `block_rq_insert`, `post-bjjUyD` | 0 / 1 | Retained refusal |

Native entry `0x80` saves the incoming context `x0` in `x19` at `0x8c`.
At `0xb8` it loads `LINUX_KERNEL_VERSION`, shifts right by 8 at `0xbc`,
compares with `0x50b` at `0xc0`, and branches below that value at `0xc4`.
The current-kernel arm reads `[x19]` at `0xc8`; the legacy arm reads
`[x19, #8]` at `0x10c`. `native-instructions.txt` retains those instructions.
The upstream `vendor/bpf/bcc/libbpf-tools/biosnoop.bpf.c:103-117` selects
`ctx[0]` for kernels at least 5.11 and `ctx[1]` for older kernels.

The retained simulator C explicitly lowers the legacy native read at
`arm64_l_8c` with `ARM64_OP_LOAD`, base `ARM64_X19`, width 64, offset 8.
The baseline B retains that read as instruction 130,
`r9 = *(u64 *)(r1 +8)`. The verifier reports
`func 'block_rq_insert' doesn't have 2-th argument`, followed by
`invalid bpf_context access off=8 size=8`.

The baseline guest resolved `LINUX_KERNEL_VERSION` to `00000700` (7.0.0).
Its verifier path reaches the legacy read through the simulator's modeled
fault outcome of the version load: B instructions 39/41 select that outcome,
45 reads the unspecified input, and 47 branches to instruction 130 when it
is zero. The successful version-load arm at 49-58 compares the version with
`0x50b00`. Thus the offset originates in P; its presence alone does not show
that the legacy arm executes on a successful version read on this guest.
`bpf-instructions.txt` and `verifier-excerpt.txt` retain the relevant path.

This task records the P-side instruction and the modeled fault reachability.
P, the generator, the verification tool and the checker retain their code.
There is no new acceptance claim or repeated load. Worktree generation setup
attempts and their errors remain under `/workspaces/kprog-raw/abccctx/`.
The task worktree is dropped after saving this record. The receipt commit
contains only these evidence files; its hash is reported at handoff.

Any follow-up on reachability must reconcile the existing native read-fault
contract with the mapped kernel-version global before changing the model.
P remains frozen, including its legacy context read.
