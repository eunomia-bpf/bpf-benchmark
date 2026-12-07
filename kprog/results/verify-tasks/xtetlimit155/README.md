# xtetlimit155: preserve narrow count cells across disjoint writes

B at a1e1e6c7a2 refused at B12528 / P0xce4 after 11,508,992 processed instructions, frame 496 B. B at ee04bcff35 refused at B12339 / P0xce4 after 7,462,611 instructions, frame 488 B. Both named representatives retain the indexed refusal for their equivalent B. Tetragon 0/14; representatives 0/2.

Candidate 48db5d7fa7 preserves a narrow cached prefix when a later write touches only other bytes in its eight-byte container. P0x62b saves the count at offset 120; P0x62f writes offset 124, whose old invalidation erased the count cache. The native accesses and flags stay represented. Each of the named and array cache fixtures passed 4,097 dynamic values and 5,280 byte interval cases.

The generation/load pipeline remains active as PID 1148316. The receipt records candidate code and measured predecessor evidence; new B verdicts are pending. See result.md for its exact output paths, source commits and continuation step. Raw output: /workspaces/kprog-raw/xtetlimit155/.
