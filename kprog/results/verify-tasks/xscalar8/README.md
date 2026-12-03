# Saved key pointer and equality-loop range diagnosis

Source inspected: master 2045653a2a140c178b9fc3df22f993a2d337defa, containing 63ebdd6692.
Retained generation: 81202ac6b77cfe80614f328f12850e6503ca19da.
Verification utility: c6db3ef927932077af2c9cbe7b9507c483d222f9.
This session records one diagnosis from retained objects and checker logs. It generated zero candidates and performed zero new loads. Production changes: zero lines.

| Application | Named programs | Before accepted | After retained accepted | New loads |
|---|---:|---:|---:|---:|
| tetragon | 14 | 0 | 0 | 0 |

inventory.tsv names all fourteen requests. Each retained verdict refuses the map lookup at B31217 with R2 type=scalar expected=fp, pkt, pkt_meta, map_key, map_value, mem, ringbuf_mem, buf, trusted_ptr_; 1143541 processed instructions, stack depth 472. The one-line summaries were read first and kept in /workspaces/kprog-raw/xscalar8/before-vlog.txt.

For post-13aOPX, P0x16bc forms rax = r15 + 0x10; P0x16c0 saves it at [rsp+0xd8]. B28387 saves tag word 0x9999600099100c60, with the cell-27 nibble equal to 6. The pointer fact is therefore present after the save.

The first erasure of that nibble in the retained checker path is B33138. It belongs to P0x1d30, mov DWORD PTR [rsp+rbx*1+0x40],eax. At B32409, R6 (the modeled RBX) is 152; B32410 adds 64 and B32411 selects cell 27. B33135 loads mask 0xffff0fffffffffff; B33137 clears the nibble; B33138 stores tag word 0x9999000000000000; B33139 clears the pointer representative. The local register and branch evidence is in erasure-excerpt.txt. All fourteen retained logs contain the same erasure and final refusal.

P's loop count is bounded before entry: P0x1650-0x1658 selects min(EDX,4); P0x16ae decrements RCX; P0x16b1-0x16b7 clamps the result to at most 3; P0x16d3 zero-extends ECX into EAX; P0x16d5 computes count = EAX*4+4; P0x16dd initializes EBX=0. P0x16fc keeps the count in R13. P0x1d1c copies it to RCX; P0x1d34 increments RBX by 4; P0x1d38-0x1d3b exits on equality. The intended store indices are 0,4,8,12.

The checker path loses the exclusions from the equality loop. B28546 continues at RBX=4 with count range 5..12 and tnum (0;0xc); it continues at RBX=8 without retaining exclusion of 8; it then continues at RBX=12 with count concretized to 8. The path subsequently visits RBX=16 and eventually 152. loop-equality-excerpt.txt retains the compared registers. This identifies the range/provenance loss that precedes the key-pointer erasure; it does not establish a P-side unsafe store.

The untouched task worktree was dropped and removed. No production commit landed. The retained 20261203T1140Z census remains bcc 24/25, cilium 57/64, katran 1/1, otel 12/14, tetragon 50/116, tracee 39/165, total 183/385. This session did not run a census.

Next step: implement a semantics-preserving B loop representation that carries the finite count and stride through P0x1d30-0x1d3b, using the native bound above. Start with kprog/verifier_shaping.py (loop shaping), the x86 generator's render_program, /workspaces/kprog-raw/xscalar8/native-trace.txt, trace_slot.py, render.py, and the two committed checker excerpts. The range invalidation at cell 27 correctly reflects the current checker path; clearing it must remain possible for an actual overlapping store. Generate the fourteen requests from /workspaces/kprog-raw/xscalar7/requests.tsv, compare each B with the retained object using bsame.py, load changed B once, and land only on acceptance gain with nothing accepted lost. The broader 63-store classification is pending.
