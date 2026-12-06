agenerr115: arm64 Tracee grouped dead-tag updates

Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1.
Production candidate 9b12dc6811a4cb67997ea34157272e0c9279b338; source 9b12dc6811a4cb67997ea34157272e0c9279b338; verification source 9b12dc6811a4cb67997ea34157272e0c9279b338; status refused; comparison different: rel .relkprobe/trusted sec kprobe/trusted; mode one-changed-B-load. Worktree drop completed.

The retained 8f44b00e5c B remains refused at B22499 after 16777217 processed instructions, frame 368 B. B22499 is the slot-8 normalization before native P0x2f5c (TBZ w9, bit 17), generated line 40894, label line 40885. The preceding source comment belongs to P0x2f58; the containing label identifies P0x2f5c. All 5711 embedded source lines match the reconstructed source.
Its one permitted diagnostic captured 1631393 instruction visits and 4789 distinct instructions in a 1073741823-byte rotating log. B22690 and B22692..B22702 each have 4465 visits and map to native P0x2f6c, STP xzr,xzr,[sp,#88]. The indexed verdict is unchanged. Full-state classes, when present, are recorded separately in entry-classes.json.

The measured change combines the 32 dead logical-tag updates before P0x2f5c into eight packed-word updates. Each mask leaves live sibling nibbles and native bytes intact. Live slots 3,4,5,26 remain preserved. Independent-array checks pass 8192 reset executions over 512 capacities and 1024 reset masks. Generation runs within 6 GiB; the 16 GiB Spark guest runs outside that limit. bsame and vindex stop retained or busy matches before loading; each changed B receives one load.

Raw evidence: /workspaces/kprog-raw/agenerr115/.
Next: Read the new indexed verdict and map its first refusal through its own BTF. If it reaches the processing limit, take that new B's one permitted state capture. Restore the saved agenerr115 candidate chain in a fresh task worktree before the next measured lowering change. Do not repeat the 8f44b00e5c load or diagnostic.
Blockers: none. Background jobs: none after completion.
