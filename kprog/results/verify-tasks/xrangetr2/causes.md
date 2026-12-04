# Remaining source-bound facts

| Request | First B refusal | Native P read | Source offset from RSP | Fact still absent |
|---|---:|---|---:|---|
| post-1JRXvY | B32877 | P0x1718, movzx esi,[rcx+rdx] | 160 | Establish the local 64-byte string zero facts across earlier writes and destination provenance. Stores at RSP+223 include P0x1071, P0x1207 and P0x14de. |
| post-6ZvgvX | B19740 | P0xdf8, movzx esi,[rcx+rdx] | 64 | P0xcad/P0xcb0 save a kernel qword at RSP+64. P0xddb selects it as the string source. No finite terminating-zero fact has been established; the original 4095 copy bound remains. |
| post-nQ2pqw | B21770 | P0x1244, movzx esi,[rcx+rdx] | 208 | Establish the P0xd3c zero at RSP+271, source+63, across earlier source-copy paths and destination provenance. |

The four cap-join requests now have acceptance at source a65bca27ce. Their earlier first source-read and destination-store refusals remain in previous-causes.md and the predecessor receipt. Current refusal logs and B records refer to each exact newly generated B.
