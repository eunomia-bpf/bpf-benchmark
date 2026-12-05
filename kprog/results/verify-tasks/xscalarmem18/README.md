# Native division input contracts

The measured-cause step covers six retained refused requests and three P sites. Production changes: 0. New generations, comparisons, loads and index claims: 0. The retained B and their source commit 123f142fa3 remain in records.json. The inspection worktree started at b4e337a585 and was dropped with no production edits.

| Application | Named requests | Accepted before | Accepted after |
| --- | ---: | ---: | ---: |
| Cilium | 5 | 0 | 0 |
| OTel | 1 | 0 | 0 |

These counts describe the named retained cohort, not a new whole-application census.

## Cilium P0xc96 and P0xdcd

For post-PuYq2a, post-a8QccF and post-jh6Quu, P0xb48 checks service count at pointer+4; P0xb4e sends an observed zero to P0xd63. The divide operand is a separate u16 read at P0xc8f, followed by DIV at P0xc96. For post-e5xyPj and post-m1VTfF, the corresponding guard is P0xc89/P0xc8f, its zero destination is P0xe9e, and the separate read and DIV are P0xdc6/P0xdcd. Each earlier guard establishes 1..65535 for that observed sample; the later map read has the request type range 0..65535. Neither DIV has a local divisor-zero branch. A zero actually read by either DIV has the native architectural-fault result.

The vendored lb.h declares count as u16 and checks zero before selecting a backend. Supplemental upstream Cilium producer evidence has Service4Value.SetCount assigning uint16(count), without a nonzero constraint. The map is a preallocated type-1 hash with flags 128. The local kernel header defines 128 as BPF_F_RDONLY_PROG: this restricts program writes, not userspace updates. The local hash implementation exchanges an old element into extra_elems and copies a new value into a reused element. These facts supply no per-invocation snapshot contract for the later count read. The exact guest-kernel source identity and the frozen producer revision were not newly established here, so this receipt does not claim a demonstrated runtime interleaving or a stable-value theorem.

The retained refusals are B2145 for the three P0xc96 requests and B2054 for the two P0xdcd requests. The header keeps native division faults visible. Eliminating that path or substituting the earlier sample would require a source-equivalence proof absent from this request contract. The refusals remain recorded.

## OTel P0xa95

For post-Odott1, P0xa81 reads ruby_procs byte+35, RubyProcInfo.size_of_value, with type range 0..255. P0xa8d selects a division width using dividend upper bits; it does not check the divisor. P0xa95 is the 64-bit DIV; P0xbc8 clears edx and P0xbca performs the 32-bit DIV. Both native zero-divisor cases have an architectural-fault result. The C division is ruby_tracer.ebpf.c:194.

Supplemental upstream producer source initializes vmStructs.size_of_value to 8, copies it to Size_of_value and publishes it through UpdateProcData. Its pinned revision and excerpts are in upstream-producers.json. This is intended producer behavior; the frozen producer revision is not in request metadata. ruby_procs is a writable type-1 map with flags 0 and a 40-byte value. The request schema expresses no singleton-8 or nonzero invariant for byte+35. The retained refusal B2896 therefore remains recorded for the permitted input domain.

## Artifacts and disposition

Evidence.json retains hashed source excerpts, P instruction excerpts and the local kernel source revision. Upstream-producers.json retains pinned official producer URLs, hashes and excerpts, explicitly separate from the frozen workload provenance. Records.json binds each retained request to its B, original source commit, log, refusing instruction and processed count. Application-counts.tsv holds the named-cohort counts.

No generator change has a justified static precondition in this step. No new B was generated and no retained B was loaded again. The kernel, loader, source P and division fault lowering have no changes. No freeze opening or production landing was needed. The task worktree was dropped. No task jobs or verdict-index claims remain active.

Exact next step: preserve these six retained verdicts in the coordinator census. If continuing this same problem, start from evidence.json sites, upstream-producers.json and the recorded request metadata: bind the frozen producer and exact guest map-lifetime implementation to an enforced nonzero/stability input contract before considering a lowering change. A nominal producer value alone does not establish that contract. Otherwise select a different still-refused compiler problem.
