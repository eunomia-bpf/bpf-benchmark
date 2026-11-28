# Retained Cilium native object and relocation evidence

The complete archive, nested request1, native ELF and literal caller hashes
match the accepted caller-export receipt. In-memory ELF parsing identifies
`cil_xdp_entry` at `.text+18128`, size812 bytes, in an AArch64 ET_REL object.
No additional binary, image or source tree is created.

The function has26 relocations:18 GOT relocations and8 CALL26 helper sites.
Within the first24 instructions, offsets8/16 address
`__config_tracing_ip_option_type`, offsets72/80 address
`cilium_percpu_trace_id`, and offset84 calls `bpf_map_lookup_elem`.
The object call word is0x94000000; its relocation remains unresolved.
The actual source label0x54 saves token0x58, and the unrelocated object word
at0x58 is0xb4000040. These facts identify the source continuation's object
offset without asserting a physical function origin or helper address.

`object-inspection.json` records the complete relocation ledger and first24
words. `inspection-receipt.json`, `inspection-script.json` and
`inspection.log.gz` retain the exact successful inspection and its provenance.
Uncompressed raw records remain under
`/workspaces/kprog-raw/formal/m5-cneg/20261122T123023Z`.

The archived checked-simulator kernel-link blob is a separate product; it is
not used as native P's loaded text. Loaded function origins, GOT/helper
resolution, native invocation admission and source/native execution remain
proof obligations. The new Lean code-data and local LINK drafts are still
under validation; this evidence record claims no accepted new theorem.
