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
