# List producer exclusion and indirect effects

The producer classification advances from 5 proved / 10 open / 0 failing to
6 proved / 9 open / 0 failing. The four named Tracee requests retain refusal.
No lowering change, generation, guest load or production landing occurred.

| Application | Architecture | Accepted before | Accepted after |
| --- | --- | --- | --- |
| Tracee | x86 | 0/2 | 0/2 |
| Tracee | arm64 | 0/2 | 0/2 |

Other applications received no work or census. Sixteen retained artifact
hashes match pside28. The retained source is generation
546f11a2606df9668d100723e8162be6c2b94dba and verification
508fd438b146880fc4b7de0b44b8087745cb7257.

## Closed producer-local row

The list row has the same immediate-write scope as the previously proved
zero/destination/redirect rows. skbuff.h:920-929 overlays tcp_tsorted_anchor
with _skb_refdst; types.h:204-206 places list_head.next first. Thus physical88
receives the next pointer. List initialization, addition, movement and
list_del_init write aligned list_head pointers. list_del writes LIST_POISON1.
Neither an aligned pointer nor low32 0x100 equals 2 or 10.

The named arm64 vmlinux __list_del_entry_valid_or_report constructs
0xdead000000000100 using mov #0x100 plus movk #0xdead, lsl #48 at
ffff80008092e8cc-ffff80008092e8d4. It obtains LIST_POISON2 by adding 0x22.
The x86 function contains the same two constants directly. This binds the
constants to executable instructions instead of adjacent configuration files.
The arm64 vmlinux SHA256 matches pside28, which established byte equality of
its BTF with retained target BTF. Full identity of an old guest image is not
inferred from BTF equality. Disassemblies and executable hashes are retained.

This local exclusion applies after an actual list write and does not require
proving that sorted ownership excludes every cgroup entry. A later restore,
copy or other write belongs to its separate open family. In particular this
row supplies no socket provenance for the word at 168 and does not establish
that the guarded helper call is unreachable on every admitted history.

## Indirect edges narrowed

__pskb_pull_tail can expand storage, consume child headers and complete
zerocopy on the live header. pskb_expand_head calls kmalloc_reserve with a
NULL skb argument; its optional pfmemalloc header writes do not use the live
header through that argument. skb_clone_fraglist acquires child references.
Release paths can invoke trace callbacks and child-header destructors.

The kernel inventory has four ubuf_info completion implementations: core,
Xen, vhost and io_uring. Xen/vhost do not use their skb argument; io_uring
uses presence and passes it to its own recursive completion. Core completion
recovers its notification header from uarg, whose constructor allocates a
separate header with sock_omalloc. The notification's error-queue callback
therefore receives a distinct header through that direct argument. This
classification does not close unknown earlier references or all indirect
effects. skb_headers_offset_update writes inner_transport_header even when
its offset argument is zero; it remains scalar metadata.

All fifteen family rows, 28 source windows, tracked-source equality checks,
constructor-size priority and exact outstanding obligations are in
evidence.json. Three small constructor spans are ordered by their measured
line counts; families whose transitive code size remains unbounded are
explicitly recorded as such. Target-admitted kfunc effects, fragment release
aliases and combined guard histories remain open.

## Retained refusal evidence

P reads u32 at physical88, tests (value | 8) == 10, loads a nonzero u64
at physical168 and calls bpf_sk_fullsock. Target sk_buff.sk is physical24;
physical168 contains mark/reserved_tailroom and inner-header scalar fields.
The P instruction excerpts and B checker states are retained in evidence.json.

| Requests | B refusal | State |
| --- | --- | --- |
| post-Kz5ys3, post-v5OkZx | B67 | R1 scalar; socket type expected |
| post-Xpuai5, post-l4q9XW | B106 | R1 scalar; socket type expected |

Source-preservation remains design.md:104-110. No new admitted history
settles semantic invalidity; no fact currently permits typing physical168 as
a socket. Raw audit: /workspaces/kprog-raw/pside29/audit.py.
Continuation: result.md.
