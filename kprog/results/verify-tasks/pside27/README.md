# Physical-word producer classification and entry boundary

The four named Tracee requests retain refusal. The producer families have
explicit proved/open rows, including the indirect-writer boundary. The global
admitted-entry proof remains open; source semantic invalidity is unestablished.

| Application | Architecture | Named accepted before | Named accepted after |
| --- | --- | --- | --- |
| Tracee | x86 | 0/2 | 0/2 |
| Tracee | arm64 | 0/2 | 0/2 |

Production changes, program generations and program loads: 0. Other applications
received no work or census. Four read-only index lookups retain refusal; all
sixteen retained P/B/context/log digests match pside25.

## Retained P, B and checker state

P reads u32 at physical88, tests `(value | 8) == 10`, reads nonzero u64 at
physical168 and passes that word to bpf_sk_fullsock. The retained x86 P has
movl at 0x11, orl at 0x19, cmpl at 0x1c, movq at 0x28 and call at 0x38.
Exact P disassemblies for all requests and B excerpts remain in evidence.json.

| Requests | B refusal | Checker state |
| --- | --- | --- |
| post-Kz5ys3, post-v5OkZx | B67 | R1 scalar; expected socket type; 65 processed; 128 B stack |
| post-Xpuai5, post-l4q9XW | B106 | R1 scalar; expected socket type; 96 processed; 136 B stack |

Both layouts put the socket pointer at physical24. At physical168 the word is
mark/reserved_tailroom, inner_protocol/inner_ipproto and inner_transport_header.
Public __sk_buff family at numeric88 and sk at numeric168 describe a separate
representation.
Generation source: 546f11a2606df9668d100723e8162be6c2b94dba.
Retained verification source: 508fd438b146880fc4b7de0b44b8087745cb7257.
The source-preservation contract is kprog/docs/design.md:104-110.

## Closed producer-family list

This partition is at storage-operation-family level. The final row explicitly
records the remaining indirect-writer obligation. A proved row states its
local output fact; composing admitted histories still requires the open rows.
No failing row is asserted without a concrete admitted history with both guards.

| ID | Bytes | Status | Producer, fact and missing obligation |
| --- | --- | --- | --- |
| 88-zero | 88..91 | proved | Fresh zero initialization and explicit clear. The immediately resulting u32 is zero and excludes the guard. Source: include/linux/skmsg.h:635-638; net/core/skmsg.c:1125-1128; pside25 zero/clear evidence. |
| 88-dst | 88..91 | proved | Typed dst installation, no-reference tagging and force-to-reference conversion. A valid dst_entry pointer is at least four-byte aligned; the sole destination tag is bit0. The resulting low two bits are 0 or 1, excluding u32 2 or 10. Source: include/linux/skbuff.h:1144-1240; include/net/dst.h:275-302; pside25 destination inventory. |
| 88-redirect | 88..91 | proved | Typed socket redirect assignment or redirect clear. The setter installs the aligned socket pointer with optional ingress bit0; a clear writes zero. Neither operation itself creates low bits 2. Source: include/linux/skmsg.h:620-638; net/core/sock_map.c:645-660,1251-1266. |
| 88-parser | 88..91 | open | Parser bit1 OR after the stream verdict. OR with 2 can create the local word 2 from a cleared word. This is a source-local value, without an admitted cgroup-entry history. Missing: Prove the header and every alias or copied/wrapped header with bit1=1 and bit0=0 cannot reach the named cgroup entry before clear/ingress tagging, including reentrant inherited callbacks. Source: net/core/skmsg.c:1125-1133; include/linux/skmsg.h:591-605; net/strparser/strparser.c:104-218,280-307. |
| 88-ingress | 88..91 | proved | PASS ingress bit0 OR. The immediately resulting word has bit0=1, excluding both 2 and 10. Later writes use the other rows. Source: include/linux/skmsg.h:615-618; pside24 PASS continuation evidence. |
| 88-list | 88..91 | open | TCP sorted-anchor next links, list init and deletion poison. Ordinary aligned next links exclude low bits 2. The field at physical88 is next, whose deletion poison is LIST_POISON1. The retained x86 poison base plus 0x100 excludes the guard. Missing: Bind the arm64 poison constant to its retained target configuration and close header admission while this union has sorted-anchor ownership. LIST_POISON2 belongs to the following pointer word. Source: include/net/tcp.h:2162-2177; include/linux/poison.h:1-28; pside25 sorted-anchor windows. |
| 88-restore | 88..91 | open | Saved destination or sorted-word restoration. Restoration recovers a saved value, including all its tags; it is not a fresh pointer constructor. Missing: Establish the saved word invariant at each of the four sorted save sites and destination save sites, then show no intervening publication with a parser-tagged saved word. Source: pside25 sorted-copy-boundary and destination-restores inventories. |
| 88-copy | 88..91 | open | skb_dst_copy, clone/copy and fragment-head metadata inheritance. __copy_skb_header copies the destination word; alloc_skb_for_msg copies from first and makes first the fragment-list head. A newly allocated wrapper is not a zero-word proof after that copy. Missing: Compose the source-word invariant with the entire fragment-head chain, including each original header identity and source copy before the parser setter. Source: net/core/skbuff.c:1555-1667; net/strparser/strparser.c:104-218; pside20 header-copy-caller inventory. |
| 168-zero | 168..175 | proved | Zero initialization of the entire loaded word. If all eight bytes remain zero at the read, the second guard fails. A later member write is classified below. Source: pside16 test-run initialized subset; pside25 layout evidence. |
| 168-mark | 168..171 | open | mark scalar writes, including earlier attached programs. mark is a writable scalar. Its nonzero value contributes to a nonzero eight-byte load and supplies no socket provenance. Missing: Exclude a simultaneous admitted u32 at physical88 in {2,10}, or establish same-byte socket provenance independently. A standalone mark assignment is not such a history. Source: net/core/filter.c:9813-9815; pside16 earlier-program evidence; word168.txt. |
| 168-tailroom | 168..171 | open | reserved_tailroom union writes. Tailroom setters write scalar lengths into the same low four bytes. Missing: Show the named cgroup entry cannot see such a write together with the physical88 guard, or prove the whole eight-byte word zero there. Source: include/linux/skbuff.h:2935-2954. |
| 168-protocol | 172..173 | open | inner_protocol or inner_ipproto union writes. Protocol setters contribute scalar protocol bits to the high four bytes of the loaded word. Missing: Close their joint entry history with parser-tagged or restored physical88, rather than assuming mark=0 makes the eight-byte load zero. Source: include/linux/skbuff.h:2956-2972; word168.txt. |
| 168-transport | 174..175 | open | inner_transport_header initialization, offset setting and adjustment. Header offsets contribute scalar bits to the same eight-byte load. Missing: Close the admitted entry history for these offset writes with physical88 in {2,10}; the mark and protocol words alone do not determine this load. Source: include/linux/skbuff.h:2974-3022; net/core/skbuff.c:2141; word168.txt. |
| 168-copy | 168..175 | open | headers-group copy and copied/restored metadata. The headers memcpy preserves the mark and inner-header word, including nonzero scalar metadata. Missing: Prove the source whole-word invariant on each copy that can feed an admitted cgroup entry, including a wrapped fragment head. Source: net/core/skbuff.c:1575,1648-1667; pside25 header-copy cases. |
| bulk-alias | 88..91 and 168..175 | open | Other aggregate initialization/copy or indirectly addressed writes. The typed member partition above covers the retained layouts. Text inventories identify candidate uses rather than proving the absence of all aliased writers. Missing: Supply an admitted-path alias/effect closure for bulk writes, helper/kfunc effects and inherited callbacks; then map each write to the preceding rows. Source: word88.txt; word168.txt; kfunc-registrations.txt; callback-ownership-candidates.json. |

## New boundary evidence

btf.c checks common kfunc registrations before program-specific ones.
helpers.c has 80 common source entries before configuration filtering; the
inventory also identifies arena, map-iteration, rqspinlock, memory-control and
test-module common sets. A local SK_SKB registration is not an effective-set
proof. Inspected SKB dynptr reads, writes and slices operate on packet bytes.

A context cast returns a trusted typed pointer. SK_SKB supplies no
btf_struct_access write operation, and the normal access checker rejects
writes to that nonallocated object. These specific routes therefore do not
add direct header-member stores. The entire indirect call-effect closure
remains open.

Fresh psock admission checks ULP and sk_user_data; parser attachment checks
TCP. start_strp saves the current callback without checking its identity.
The whole-production inventory contains 79 assignment candidates in 33 files,
including saved fields/restores. Of 67 selected direct stores, 44 have nearby
sk_user_data references. A nearby reference is not an exclusion proof: each
requires admission, lifetime and restoration reasoning. Driver and filesystem
clients are included alongside net/.

Fragment wrapping copies first's metadata and links first as frag_list.
A fresh wrapper thus preserves the source-word obligation. The evidence has
38 source windows in 13 files, all matching kernel HEAD
7647a62dea39f0515785a55c1afd64ba8b1456bf.

Raw artifacts: /workspaces/kprog-raw/pside27/.
Exact continuation: result.md. Source excerpts, digests, lookups, producer
obligations and callback inventory counts: evidence.json.

The inspection worktree was dropped at 2026-12-05T05:55:43Z with an empty
tracked diff; its saved status is in
/workspaces/kprog-raw/worktrees-saved/kprog-pside27-20261205T055543Z/.
