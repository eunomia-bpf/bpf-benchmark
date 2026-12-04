# Tracee local-string refusal instructions

Native P proof objects compare byte for byte across the retained census, current source and this candidate. The initial source refusal is a byte read from the private native stack; the copy's original equality bound is 4095. The generated B reads the same source bytes and keeps the original exits. The source-fact pass carries a zero known to occur in a fixed local interval: on the copy path, all preceding bytes were nonzero, so the last byte of that interval is zero.

| Request | Current-source first B refusal | Native byte read | Source offset from RSP | Missing fact |
|---|---:|---|---:|---|
| post-1JRXvY | B32070 | P0x1718, movzx esi,[rcx+rdx] | 160 | The local 64-byte string has zero stores including P0x1071, P0x1207 and P0x14de at RSP+223. The current pass does not establish the fact across its earlier writes and destination provenance. |
| post-6ZvgvX | B19125 | P0xdf8, movzx esi,[rcx+rdx] | 64 | P0xcad/P0xcb0 load and save a kernel qword at RSP+64; P0xddb selects that stack address as the string source. No finite local terminating-zero fact was established. The original 4095 loop bound permits reading beyond the remaining frame. |
| post-9DzzgJ | B322967 | P0x6fea, movzx esi,[rcx+rdx] | 16 | P0x6f8c stores 0x002e2e2e at RSP+16. The byte at source+3 is zero. |
| post-AbkoOn | B322276 | P0x710b, movzx esi,[rcx+rdx] | 32 | P0x70ad stores 0x002e2e2e at RSP+32. The byte at source+3 is zero. |
| post-MvJzrl | B319184 | P0x6f7b, movzx esi,[rcx+rdx] | 16 | The immediate local word is 0x002e2e2e. The byte at source+3 is zero; the native excerpt accompanies this record. |
| post-nQ2pqw | B21453 | P0x1244, movzx esi,[rcx+rdx] | 208 | P0xd3c stores zero at RSP+271, source+63. Earlier source-copy paths and destination provenance still need a must-zero proof. |
| post-nSmuIH | B393638 | P0x7abb, movzx esi,[rcx+rdx] | 124 | P0x7a5d stores 0x002e2e2e at RSP+124. The byte at source+3 is zero, including this unaligned native word. |
| post-wupDSy | B15316 | P0xe01, movzx esi,[rcx+rdx] | 32 | P0xd74 stores zero at RSP+47; earlier zero exits in the unrolled copy also establish a zero within these 16 bytes. |

The candidate retains the same B for post-1JRXvY, post-6ZvgvX and post-nQ2pqw. Their current-source refusals are reused. These records make no added assumption about an unknown source byte or kernel qword.

# Following destination-cursor refusal

At candidate 90e86138fb, the four literal-word requests refuse on the first destination byte store, with copy index zero. The checker presents event_data_map value_size=32536, destination fixed offset 141, variable maximum 65535, and final offset 65676. The new first refusal is at the destination store with copy index zero. These four runs do not complete the copy loop; the terminating-byte projection is present in the emitted B.

| Request | Candidate B store | Native store |
|---|---:|---:|
| post-9DzzgJ | B323172 | P0x6fee |
| post-AbkoOn | B322481 | P0x710f |
| post-MvJzrl | B319393 | P0x6f7f |
| post-nSmuIH | B393835 | P0x7abf |

P0x6f97/P0x6f9d in post-9DzzgJ compare the zero-extended cursor with 27901 and take the below branch; otherwise P0x6f9f/P0x6fa4 assign 27900 to the stored word and AX. P0x6fa8 zero-extends AX before forming the destination. The other three native excerpts show the corresponding cap. The next fact to preserve is this unsigned 16-bit cap across the branch join; the permitted maximum is 27900, not 65535. Start with verifier_shaping.py x86_unsigned_caps, x86 range/low-word representations and packet_bounds_ir.cpp guard projections. Keep the native clamp and both native stores unchanged.
