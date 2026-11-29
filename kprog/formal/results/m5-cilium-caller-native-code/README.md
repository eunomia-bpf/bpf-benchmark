# Actual Cilium object words and first LINK continuation

The retained request1 `request.native.o` is an AArch64 relocatable ELF.
`cil_xdp_entry` occupies812 bytes at `.text+18128`. `object-inspection.json`
binds the complete archive, nested request, native object, literal captured
caller, function bytes, first24 words and all26 function relocations by hash.
The object is parsed in memory; no second binary build or image is created.

`Arm64CiliumCallerNativeCode` contains those actual24 words. Its kernel
certificates use the imported LNSym decoder. The five relocated words in this
prefix are excluded from `UnaffectedCode`: GOT pairs at offsets8/16 and72/80,
and CALL26 at84. The object BL word is0x94000000 with an unresolved
`bpf_map_lookup_elem` relocation, not a loaded branch target.

The original source LINK at0x54 saves token0x58. The actual unrelocated object
instruction at0x58 supplies a distinct label-to-physical-origin+88 mapping.
`continuation` derives its fetched-code observation from the explicit
unaffected-code certificate; it does not assert that a particular invocation
has loaded the object, equate all tokens with PCs, or resolve a helper target.

The first direct attempt's exact457-byte log and source hash are retained in
`stage1.log.gz` and `stage1-failure.json`; the repair only unfolds a closed
predicate before deciding it. The statement, data and limits are unchanged.
Batch validation and complete proof logs are in
`../m5-cilium-caller-linked-inline-link/`. Exact raw sources, inspection output,
logs and receipts remain under
`/workspaces/kprog-raw/formal/m5-cneg/20261122T123023Z`.

Loaded physical origins, helper/GOT relocation values and actual invocation
admission remain separate M5 obligations. The archived checked-simulator
kernel-link blob is a different product and is not used as this native P's text.
