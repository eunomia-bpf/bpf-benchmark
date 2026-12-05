The postfix paths compare EBX against 127 at P 0x12a4 and 0x154d. Their JA edges leave the fill path. Both paths use a 132-byte string_postfix_maps_heap value and set RDI to value+4. P 0x1a32 copies EBX into EDX before the memset at P 0x1a36. Thus the count on these paths is 0..127 and the largest written offset is 4+126=130. A zero count writes no byte.

The prefix paths set EBX with MOVZX from AL at P 0x1776 and 0x18fa, bounding their counts by 255, and use the 16384-byte string_maps_heap. These paths share the memset instruction; a combined count bound does not encode its relation to the destination map.

The grouped fill previously compiled many interior bounds as equality tests. The committed identity barrier retains its existing unsigned loop condition across unrolling. The empty assembly emits no operation and preserves the loop index. No new runtime refusal is introduced. The bytes and count remain those of P.

513 native unit cases cover counts 0..512, exact byte values and surrounding sentinels. The BPF assembly comparison shows unsigned range tests retained through the unrolled body. The prior refused B at 0878c3ceec keeps its recorded verdict.
