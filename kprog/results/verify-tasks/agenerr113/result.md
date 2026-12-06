agenerr113: arm64 Tracee dead saved-tag lifetimes at bit-test joins

Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1.
Candidate source cd39481673375fe5d4c8047ef1e0b90e2ca05a98; verdict refused; mode one-changed-B-load; comparison different: rel .relkprobe/trusted sec kprobe/trusted. Worktree drop completed.
Restored e423aa906b chain as 2af1016b61, 361f025b32, 74616c3e2e; production change cd39481673.
At retained B20015/P0x2f5c, fp-120 maps to slots 20..23, fp-136 to slots 25,27..31, fp-152 to slots 8,10..15. Reaching definitions, last native reads and first successor reads/definitions are in native-lifetime-evidence.json. All 17 measured tag slots are dead before their next definition. Native live saved slots 3,4,5,26 remain intact.
Normalize 32 dead saved tags at P0x2f5c and analogous tags at 13 bit-test joins under the existing stack-alias exclusion proof. Native bytes and effects remain intact. First-read path checks pass at all 13 joins; the independent packed-tag reference passes 307200 updates across 512 capacities and its BPF operations compile. Retained generated-source mapping matches 3763 embedded BTF lines with zero mismatches.
Before: 2475 observed classes in 5584 complete records at P0x2f5c, source e423aa906b. Ignoring the three dead fields yields a projection of 2343 classes. After: unmeasured; no diagnostic capture of this changed B was taken. The projection is not an after measurement.
Verification source: cd39481673375fe5d4c8047ef1e0b90e2ca05a98. Raw evidence: /workspaces/kprog-raw/agenerr113/.
Next: Capture the changed B once if its indexed verdict is the processing limit. Map its P0x2f5c entry using DWARF/BTF and count full captured classes; before at e423aa906b is 2475. Inspect the remaining live saved representatives, preserving native live slots 3,4,5,26. Restore the saved candidate chain from 2af1016b61,361f025b32,74616c3e2e,cd39481673 only in a fresh task worktree if the next step needs source.
Blockers: none for continuation. Background jobs: none after pipeline completion.
