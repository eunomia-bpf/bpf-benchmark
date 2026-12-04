# Cgroup skb entry and byte-range representation

The native cgroup skb entry receives the physical kernel `sk_buff`
address. Offset 88 names the `_skb_refdst`/redirection union; offset 168
names the 4-byte `mark`/`reserved_tailroom` union. P reads 8 bytes at
offset 168, extending through the following physical fields. The ordinary
compiled eBPF object uses public `__sk_buff` offsets, which its stock
context converter translates. P's entry address and offsets are recorded
separately in `pside7-evidence.json` and `pside7-evidence.tar.gz`.

The following byte-guard results and acceptance counts are the retained
public-context phase at commit `7ab7b60c21`. Each historical result remains
associated with that phase's B.

The native IPv4 byte guards test the high nibble and compare the even-masked
low nibble against six before shifting the byte. The shaping pass preserves
these guards as equivalent scalar intervals and preserves each architectural
register result. AArch64 keeps the complete byte guard through UBFIZ and its
32-bit arithmetic. Each instruction sequence has no intervening incoming
branch. The x86 shift's flags are dead; AArch64 comparison flags are retained.

| Architecture | Application | Requests | Accepted before | Accepted after |
|---|---|---|---:|---:|
| x86 | Tracee | post-Kz5ys3, post-v5OkZx | 0/2 | 2/2 |
| arm64 | Tracee | post-Xpuai5, post-l4q9XW | 0/2 | 2/2 |
| x86 | Cilium | post-7bhy3x, post-JQno3I, post-lDNzGx | 3/3 | 3/3 |

These are this task's request counts. Application census totals remain in
the coordinator's census.

The accepted x86 Tracee B processed 14,544 instructions, stack 160 bytes.
The accepted arm64 Tracee B processed 17,407 instructions, stack 136 bytes.
The retained Cilium verdicts remain accepted after generation and one load
of each different B. No accepted request in these cohorts was lost.

Raw records: `/workspaces/kprog-raw/pside/`. `masked5-comparison.json`,
`armhigh2-comparison.json` and `accepted-comparison-corrected.json` record
canonical object comparisons. `masked5-verdicts/`, `armhigh2-verdicts/` and
`accepted-verdicts/` retain checker output and request context. The shared
verdict index records the actual arm64 loads on spark-9773. The verification
tool source is commit `508fd438b146880fc4b7de0b44b8087745cb7257`.

The boundary checks cover 56,064 x86 branch/result cases, 262,144 AArch64
bitfield-result cases, all 256 byte values for the combined AArch64 guards,
and rejected matching when registers, masks, thresholds, incoming branches
or observed x86 flags differ. Raw check results are `range-checks.txt` and
`high-range-checks.txt`.

Other prior P-side records remain under active audit. `audit-x86.json` and
`audit-arm64.json` distinguish a refusal at a recovered source read, a private
B frame or analysis limit, and a missing full native input/path witness.
Those records are intermediate evidence, not final unsafe-P classifications.


## Physical-entry correction, 2026-12-04

Production commit `19a5fb6e36` removes the two cgroup-only context overrides
and their calls (2 inserted, 53 deleted production lines). It follows the
design's faithful-ISA interpreter requirement. The native loader submits P
without a public-context wrapper. The cgroup runner passes the physical
skb; the x86 and arm64 native JITs copy the linked image after their ordinary
prologue while retaining the incoming first argument. The linked proof
products retain P's offset-88 guard and offset-168 8-byte read.

Seven B were generated from base `8dc8202869` with precisely this correction.
All seven are canonically equal to retained B and have matching indexed
contexts. Zero B were loaded again. Verification source commit:
`508fd438b146880fc4b7de0b44b8087745cb7257`.

| Architecture | Application | Physical accepted before | Accepted after | Requests |
|---|---|---:|---:|---:|
| x86 | Tracee | 0 | 0 | 2 |
| arm64 | Tracee | 0 | 0 | 2 |
| x86 | Cilium | 3 | 3 | 3 |

The historical public-context phase accepted both Tracee requests per ISA.
The corrected physical-context B retain refusal: x86 B64, processed 62,
stack 128; arm64 B96, processed 86, stack 136. Each reports `access beyond
struct (anon) at off 0 size 8`. Those historical acceptances remain recorded
for their original B. No accepted physical-context B in this cohort was lost.

The field-width refusal identifies a checker boundary, not a complete native
counterexample. The branch reaches the read only when
`(u32(skb+88) | 8) == 10`, requiring the loaded word to be 2 or 10.
Offset 88 is a union with a destination pointer and socket-redirection state;
the latter has a strparser flag in bit 1. This step has established neither
a complete cgroup input taking that path nor a proof excluding it. The
native memory-to-register load also has the existing recovery contract.
All four requests therefore remain unresolved for whole-P safety.

Start the next step from `pside7-entry-runtime.txt`,
`pside7-linked-P-prefixes.txt`, the four `pside7-post-*-B-window.txt`
files, and `pside4-inventory.json` under `/workspaces/kprog-raw/pside/`.
Resolve the physical guard input/path and recovered read before assigning
a final P-side refusal class. Then continue the remaining named inventory.
No generation or load process remains from this step.

## Physical field and helper contract audit, pside8

Both target BTFs describe a 232-byte sk_buff. The real sk pointer is at24.
The 8-byte native read at168 covers the mark/reserved_tailroom union,
the inner-protocol union and inner_transport_header. Its bytes168..175
are inside that object. This establishes the read's byte interval and the
checker's field-width boundary. A complete admitted native input/path
counterexample remains unresolved for post-Kz5ys3, post-v5OkZx,
post-Xpuai5 and post-l4q9XW.

P passes the nonzero result to bpf_sk_fullsock, whose argument contract is
ARG_PTR_TO_SOCK_COMMON. The ordinary raw eBPF instruction arrays instead
read public __sk_buff family/sk fields at88/168. pside8-layouts.json and
pside8-instruction-evidence.txt preserve target layouts, source instruction
prefixes, linked native instructions with helper relocations, and short
retained checker windows. A future faithful scalar read must preserve
physical bytes and the following helper's type contract.

pside8-inventory.tsv records all62 named requests with their retained
source/log and next question. Retained accepted counts before/after:
x86 Tetragon0/17, Tracee0/15, Cilium3/8, OTel0/1; arm64 Tetragon0/15,
Tracee0/6. These are the inherited62-request snapshot, with zero new
generations and zero new loads in pside8. No production change landed.
result.md names the exact continuation and files. The task worktree was
dropped with no source changes; no background process remains.
