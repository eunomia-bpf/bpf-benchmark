# Physical-entry socket argument: instruction facts and retained verdicts

The named step ends with the cause recorded. Production changes: none.
The four named Tracee requests retain their same-byte candidate refusals.
This receipt adds an instruction-level entry audit and read-only index lookups.
New generation, load and performance runs: zero.

| Application | Architecture | Named requests accepted/total before | After |
| --- | --- | --- | --- |
| Tracee | x86 | 0/2 | 0/2 |
| Tracee | arm64 | 0/2 | 0/2 |

These are the four-request task counts. Earlier acceptances remain associated
with their own B and source commits. No application-wide master census ran.
The inherited 62-row physical-entry inventory remains 3/62; see
`../pside/result.md` for its application breakdown and scope.

`evidence.json` contains each retained native P entry disassembly, the B
instruction and checker state at refusal, file hashes, current index lookup,
target layout evidence and line-numbered kernel-source excerpts. `vlog.tsv`
contains the four compact historical log summaries. `audit.py` records the
read-only extraction. Raw output: `/workspaces/kprog-raw/pside15/`.

P reads u32 at entry+88, ORs it with 8, and requires equality to 10. The full
32-bit condition means the original word is 2 or 10. P then reads u64 at
entry+168 and checks nonzero before passing that exact value to
`bpf_sk_fullsock`. On x86 those reads are at P+0x11 and P+0x28 with the
helper relocation at P+0x39. On arm64 they are at P+0 and P+0x28 with the
helper relocation at P+0x30. These instructions appear in both requests of
each architecture. No intervening instruction establishes pointer provenance.

Both retained physical target layouts place `mark`/`reserved_tailroom` at168,
`inner_protocol` at172 and `inner_transport_header` at174; `sk` is at24.
The cgroup entry path assigns the actual socket to `skb->sk`. The ordinary
public `__sk_buff.sk` access has offset168, and stock context conversion
reads physical `sk` at24. That public-context address conversion and the
native P read of physical bytes168..175 denote different memory locations.

The same-byte B reads into a stack slot through `bpf_probe_read_kernel`.
At x86 B65 / arm64 B104 the stack reload yields `R1=scalar()`; the nonzero
branch refines it to `R1=scalar(umin=1)`. The following helper call is refused
at x86 B67 / arm64 B106 with
`R1 type=scalar expected=sock_common, sock, tcp_sock, xdp_sock`.
The kernel helper prototype requires `ARG_PTR_TO_SOCK_COMMON`.
Each exact B/context still has one indexed historical load.

The instruction-local guard facts justify a nonzero scalar. They do not
justify socket-pointer provenance for physical bytes168..175. A sound
same-byte refinement needs an additional whole-entry-domain invariant;
this audit establishes none. This is an unresolved source-contract proof
obligation, not a new whole-P semantic rejection or a feasible-input
counterexample. The earlier test-run-only observation does not establish
an invariant for every admitted cgroup attachment.

The inspected kernel is `7647a62dea39f0515785a55c1afd64ba8b1456bf`.
The retained candidate generation source and verification source are named
in `evidence.json`; the original candidate remains unlanded. No new
candidate B was generated, so no bsame comparison or load claim was needed.
The clean task worktree was dropped after the audit.

The exact next step and starting files are in `result.md`.
