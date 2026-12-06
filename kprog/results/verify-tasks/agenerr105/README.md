Candidate verification for post-xKDiTz. Tracee named requests: 2/3 retained before this change.

B at 376970aec9 was refused at B13134 (P0x4f08), processed 4593648. The scalar saved at native stack byte 40 reaches the later address expression with a tag interval 0..11. This candidate separates logical slot 5 from the other packed tag fields and retains the saved-link candidate chain. Tag-array equivalence and BPF macro compilation passed.

B at 6de072b82418e7fb77dbdf577a1d810353f7b453: refused; processed=4750368; first refusal=B19818. Comparison: different: rel .relkprobe/trusted sec kprobe/trusted; claim exit=1; mode=one-changed-B-load. Verification source: 6de072b82418e7fb77dbdf577a1d810353f7b453. Tracee 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1.

Next: Restore candidate 6de072b82418e7fb77dbdf577a1d810353f7b453, map refusal B19818 to P and inspect its measured source facts; preserve this verdict and generate only a changed B. No duplicate ordinary load or second capture of the retained B.
