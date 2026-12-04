# Entry ABI and retained typing cause

The four named Tracee requests retain their recorded refusals. This static
artifact audit records the compiler-interface blocker. The task's global
entry-history proof remains incomplete; no new typing fact is asserted.

| Application | Architecture | Named accepted before | Named accepted after |
| --- | --- | --- | --- |
| Tracee | x86 | 0/2 | 0/2 |
| Tracee | arm64 | 0/2 | 0/2 |

Other applications received no work or census.

## Exact retained cause

| Requests | P instruction | B helper instruction | Checker state |
| --- | --- | --- | --- |
| post-Kz5ys3, post-v5OkZx | load 64-bit word from first argument +168; test nonzero; call bpf_sk_fullsock | 67 | R1 scalar, expected socket type |
| post-Xpuai5, post-l4q9XW | load 64-bit word from first argument +168; test nonzero; call bpf_sk_fullsock | 106 | R1 scalar, expected socket type |

Both current entry macros provide the physical kernel-context address to P.
The retained target layouts put the actual socket field at physical24;
physical168 includes scalar mark and inner-header metadata. The public
__sk_buff field at numeric offset168 describes a different representation.
The P guard reads physical88, tests membership in {2,10}, and then tests
the physical168 word for nonzero. B preserves the physical168 read.

The B value has a scalar interval after the nonzero test. Neither that
interval nor containment of the read in the object establishes socket
provenance. Substituting a socket-field read from a different representation
requires an independently established same-value relation. No such relation
or global guard-exclusion proof is established here.

The unchanged checker therefore retains its ordinary static refusal. This
records a missing typing obligation, without concluding P is semantically
invalid and without constructing an admitted execution history. The design
at kprog/docs/design.md:104-110 calls for a faithful interpreter and ordinary
abstract interpretation; no lowering change is supported by this evidence.

## Verification and limits

All sixteen retained P/B/context/log hashes match pside20. Four read-only
verdict-index lookups match the retained refusal digests. The logs report
65 processed instructions and 128 B stack for each x86 request, and
96 processed instructions and 136 B stack for each arm64 request.
The kernel source files pinned by pside20 match their recorded hashes.
The layout tables are retained pside16 evidence, not fresh BTF extraction.
The entry macros and design excerpts are hashed at the audit's shared head.

The callback attachment, overlapping restoration and header-alias lifetime
induction requested by the prompt was not completed in this audit. The
predecessor's global obligation remains open. evidence.json preserves each
P instruction excerpt, B refusal excerpt, object, log, digest and source
commit, and identifies completed and incomplete scope explicitly.

Production changes: 0. Generations: 0. Loads: 0. Background jobs: 0.
Raw audit and lookup receipts: /workspaces/kprog-raw/pside21/.

The unchanged pside21 worktree was dropped at 2026-12-04T19:09:03Z.
Saved worktree receipt: /workspaces/kprog-raw/worktrees-saved/kprog-pside21-20261204T190903Z.
