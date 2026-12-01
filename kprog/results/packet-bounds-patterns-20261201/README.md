# Cilium packet-bound patterns (2026-12-01)

One-shot verification task: retained ARM check4 (39 packet-offset refusals)
and x86 stopped check152127 (45). No root build, guest or target execution.

## Saved context at an entry headlen guard

The recorded Cilium cil_from_container producer copies X0 to X19, loads
len/data_len through X0 and loads data through X19. The previous ARM guard
recognizer rejected that successful data load. It now tracks only proven
full-width MOV context aliases, kills aliases on writes, and rejects context
writeback. The existing no-call, no-external-store, no-alternate-entry prefix
restriction and original unsigned scalar test remain. The checked pointer is
still the pointer installed in the simulator register used by the packet read.

check_patterns.py passes 14 checks, including narrow/unknown/overwritten alias,
context writeback, incoming edges, pre-guard helper/store and wrong fields.
It renders a slice from the actual cil_from_container input and compiles it
offline to BPF. The BPF contains the public data_end read and guarded packet
access; no B was loaded. Full-entry matcher admission rises from 1 to 2 of
61 explicit-symbol Cilium entries (tail_handle_arp and cil_from_container).
This is pattern coverage, not proof that 2 full historical requests now pass.

The fix changes only the ARM generator. Shared and x86 generator behavior
remains unchanged. Current accepted e91 root/export and native P stay intact.
Remaining classes include guards after helpers, nonadjacent/dynamic headlen
tests and computed end-pointer comparisons; their retained-input census is
recorded separately as it becomes available.

## Retained refusal census

census.json/census.tsv retain all 39 ARM check4 and 45 x86 check152127
source IDs, tags, verifier tails and input hashes. All are TC programs.
The initial native-shape scan finds constant-headlen guards before calls
among candidate inputs for 8/6 ARM/x86 refusal rows and after calls for
16/17 rows. These memberships overlap; they are not counts of repaired B.
Fifteen/twenty rows have no adjacent LDP/SUB/CMP pattern in the explicit
manifest candidates; six rows on each ISA have no explicit manifest symbol.

The source IDs and tags identify the exact historical refusals. Current
manifest matching by its exact program field leaves 21 ARM and 24 x86 rows
with multiple candidate objects or unresolved manifest rows. We retain those
ambiguities instead of treating truncated names as exact request identities.
The ARM native candidates describe common Cilium source shapes; they do not
establish the instruction layout of the historical x86 P. Full lost post
request/native inputs are still needed to disambiguate those rows.

## Computed SKB packet end, including fresh post-call revalidation

cil_to_netdev's native sequence forms headlen in W9 from len/data_len,
then X9 = X8(data) + X9(headlen), and compares a header pointer through
other registers against that computed end. The common IR pass now expresses
that same endpoint as the public data_end field. This preserves the endpoint
value on the frozen valid-SKB contract; it adds no packet length assumption.

The rule requires the data capture and both 32-bit headlen field captures to
be current on every predecessor path. Unknown calls/writes between captures
and the addition decline the rewrite; fresh captures after a call can match.
Signed extensions, wrong fields/context and XDP sections remain unchanged.
Both operand orders and frozen register aliases are supported. This rule is
needed for the same SKB source expression on both ISAs; other shared behavior
is unchanged. No per-program selection or new runtime option is added.

check_packet_ends.py passes 15 offline IR cases (5 positive, 10 negative),
including a mutation on only one predecessor. The canonical host packet-bounds
compiler was rebuilt with its existing CMake target; the ARM root, export and
packaged ARM compiler were not rebuilt or changed. This is IR/compiler
validation, not a full historical request or stock-verifier pass.
