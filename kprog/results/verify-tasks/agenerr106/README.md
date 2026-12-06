Candidate verification for post-xKDiTz. Tracee named requests: 2/3 retained before this change.

B at 6de072b82418e7fb77dbdf577a1d810353f7b453 was refused at B19818 (P0x4e10), processed 4750368. P reloads x10 from native stack byte 32 at P0x4df8; its tag has interval 0..3 at the refused read. This candidate separates logical slot 4 from other packed tag fields and retains the saved-link and saved-scalar candidate chain. Independent tag-array equivalence across 512 capacities and 307200 updates, plus BPF macro compilation, passed.

Generation at a63f40de73307d3f642c70c4313b551f9c1f470f ended in the clang frontend with an allocation failure under the 6 GiB limit. The tag update is now parsed once in an always-inlined function with the same storage and values. Independent-array validation covers 512 capacities and 307200 updates; BPF compilation passes.

B at 346e03caa9320993b4d29ecdbb2cff0780bc786f: refused; processed=16777217; first refusal=B20283. Comparison: different: rel .relkprobe/trusted sec kprobe/trusted; claim exit=1; mode=one-changed-B-load. Verification source: 346e03caa9320993b4d29ecdbb2cff0780bc786f. Tracee 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1.

Next: Restore candidate 346e03caa9320993b4d29ecdbb2cff0780bc786f, map refusal B20283 to P and inspect its measured source facts; preserve this verdict and generate only a changed B. No duplicate ordinary load or second capture of the retained B.
