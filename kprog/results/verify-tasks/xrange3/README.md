# x86 affine intervals with current saved-pointer shaping

Candidate 1bc27b4b6a applies the predecessor affine interval representation to master 2045653a2a. It changes kprog/verifier_shaping.py and kprog/x86/trusted_specializer.py by 57 production additions and one deletion. The design.md compilation step 2 contract is faithful interpreter specialization followed by the stock checker. The unsigned source interval is equivalent to the existing LEA/CMP/JB condition; the LEA destination and flags remain emitted.

All 17 named requests generated successfully. Canonical comparison against the retained xrange2 B found 17 changed objects. Each changed object was loaded once in one of six sequential 3 GiB guests with two load workers and retained inner-map shapes. Verification-tool commit: c6db3ef927932077af2c9cbe7b9507c483d222f9. Syntax compilation, diff checking, 10010 arithmetic equivalence cases and four recognition negatives passed. No timing run occurred.

| Application | Before accepted | Candidate accepted | Before refused | Candidate refused |
|---|---:|---:|---:|---:|
| Tracee | 0/15 | 0/15 | 15 | 15 |
| Tetragon | 0/2 | 0/2 | 2 | 2 |

These are named-request counts. The retained application census at 20261203T1140Z is Tracee 39/165, Tetragon 50/116 and total 183/385. This session produces no new whole-corpus census. inventory.tsv and vlog-summary.tsv record every request's individual result and processed count. native-mapping.tsv identifies the P instruction behind each current first refusal. comparison.tsv records the canonical comparison before loading. Raw B, logs, generation records and checking scripts remain in /workspaces/kprog-raw/xrange3/; artifacts.sha256 identifies each per-request artifact.

## Saved-pointer diagnosis

For post-GZE1UT, P0x2e calls bpf_map_lookup_elem(event_data_map), P0x3c copies the result into RBP, and P0x221 saves RBP at [rsp+8]. P0x1ede restores that saved RBP, P0x1f73 computes RDI = RBX + RBP + 138, and P0x1f86 stores eight bytes through RDI. The other five requests independently map their new refusal to the same P0x1f86 store.

The predecessor B38567 refusal included a whole-frame saved-fact clear after P0x1dcb memset. Master 63ebdd6692 already preserves untouched caller facts across that call. Applying the affine candidate on the current master exposes another saved-fact erasure: P0x1eb4 is mov DWORD PTR [rcx+r14+138],eax. RCX is the scalar offset and R14 carries event_data_map provenance. P0x1eab compares RCX with 0x6cfb before this store. The generated physical destination is a map-value address; X86_SIM_L_EXEC_STORE nevertheless passes only X86_SIM_L_REG_TAG(DST), the scalar RCX tag, into X86_SIM_L_STORE_ADDR_TAGGED_OFFSET. Its scalar arm clears every saved stack fact, including the unrelated [rsp+8] cell.

The new checker's trace maps B48605 to that P0x1eb4 store. B48605..48608 clears the saved cell's tag and pointer representative. At B35197 the subsequent P0x1ede reload reads the byte arena as scalar with a zero saved tag. B35726 adds that scalar RBP to the bounded RBX, and B38060 refuses the eventual P0x1f86 store: R2 invalid mem access 'scalar'; processed 45096, stack 424. post-GZE1UT, post-Gx7hFK, post-ei9IjK, post-fQC7PG, post-i1uoaS and post-y674rb all have that new first refusal and count. This is a B-side provenance-loss diagnosis; the native store is not classified as a P-side defect.

The remaining eleven requests retain refusals at their mapped P accesses. Their complete P-side/B-side cause classifications remain pending. This session completed one candidate's generation/load batch and the saved-pointer diagnosis. Accepted gains: zero; accepted losses: zero. The candidate is saved and not landed. The task worktree is dropped after this batch; drop.txt records its saved location.
