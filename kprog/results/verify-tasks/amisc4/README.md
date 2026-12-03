# Arm64 Tetragon suffix-offset classification

Generated both named B objects from task-worktree source 2c7ee0c04054d6a4876236304e1a51fcf66c9bda, with ARCH=arm64 and the recorded arm64 kernel BTF. Both generated successfully. Compared each with the latest retained B named by the 20261203T200633Z census and with the amisc task receipt: all four bsame comparisons are same. The retained stock-checker verdicts are reused; this task performs zero new loads. programs.json records generation identity, canonical comparisons, native and metadata hashes, each retained log, and the verification-tool and loader-binary identities.

| Application | Request | Before | After | Refusing B / native P | Processed |
|---|---|---|---|---|---:|
| Tetragon | post-5sOQk2 | refused | refused, P-side | B5078 / P0xaf8 ADDS X2,X23,X19 | 6830 |
| Tetragon | post-Z9ztjU | refused | refused, P-side | B4026 / P0x7c8 ADDS X2,X23,X25 | 2158 |

Tetragon named-request acceptance is 0/2 before and 0/2 after. The two requests add no gain and lose no acceptance. Application-wide counts remain census-owned. Production changes: 0 lines; test changes: 0 lines. The clean task worktree is dropped; the classification and evidence are committed separately.

The refusal in both retained logs is "math between map_value pointer and 4294967168 is not allowed". vlog.tsv provides the one-line first view. The native instruction and checker windows independently trace the offset from the actual map load, through its subtraction and select, to the refusing pointer addition.

For post-5sOQk2, P0x38/P0x40 derive X29=process_call_heap+24256. P0x3e0 initializes its field at +1360 (map offset 25616) to 4096; P0x4ec reloads that writable field. For an admitted reload of 9, P0x4f0 writes W24=0xffffffff. P0x4f4's CMP has Z=1, so signed B.GT at P0x4fc is false. P0x504 sets X23=buffer_heap_map+4096, and P0x50c branches to P0x9f8. SUBS/CSEL at P0x9f8/P0xa04 produce W19=0xffffff80. The W write zeros the upper half, so X19=4294967168. P0xaf8 adds that value to X23. B1496/B1515, B4414/B4421, and B5073/B5078 show the same load, arithmetic, spill and pointer addition.

For post-Z9ztjU, X20 holds execve_msg_heap_map. P0xb0 initializes offset 6208 to 4096; P0x1bc reloads it. Reload 9 reaches W24=0xffffffff at P0x1c0. The signed GT at P0x1cc is false; P0x1d4 sets X23=buffer_heap_map+4096, and P0x1dc branches to P0x6c8. SUBS/CSEL at P0x6c8/P0x6d4 produce W25=0xffffff80 and X25=4294967168. P0x7c8 adds it to X23. B549/B569, B3356/B3364, and B4021/B4026 carry the corresponding value. This agrees with the earlier azcopy4 instruction diagnosis.

scalar-arithmetic.txt records the NZCV bits and widths. In particular, the operand is the zero-extended 32-bit result 0x00000000ffffff80, not sign-extended -128. The separate 255-byte first-copy cap does not constrain the suffix source offset. buffer_heap_map's value size is 4352; the derived relative offset is 4294971264. Subsequent native sign-bit branches provide no map-size bound.

Both source maps are one-entry PERCPU_ARRAY maps with map_flags=0. programs.json records their metadata: process_call_heap value size 25632; execve_msg_heap_map value size 6224. The live retained kernel source and verify_guest.py snippets in map-contract.txt show writable, unfrozen creation and ordinary per-CPU updates copying into the possible CPU slots. The prior local initialization does not make this later external load constant. No concurrent update or native memory failure was observed. This matches the earlier aloopexit12 map-contract decision.

Both named P-side completion conditions are satisfied: the missing offset bound belongs to frozen P, and B faithfully retains that value and the stock-checker refusal. There is no production candidate. Next coordinator action: mark these two current-census requests as P-side using programs.json, retain their existing verdicts, and continue the next independent refusal task. Start with this receipt and the two native/checker window pairs. No generation or load process remains; no timing run was performed.
