aframe151: independent arm64 word-9 stack tag

Request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY (Tracee).
Candidate production commit: b87596916c7ca29a0f4a55df44a4125b9e694a9b — Keep the arm64 word-9 stack tag independent.
Verification source commit: 7557b629fb.
Disposition: saved and dropped; landed=False, saved-and-dropped=True.
Tracee named cohort before: 0 accepted / 1 refused; after: 0 accepted / 1 refused on landed source.
The candidate has refused.
Other applications: zero generations and zero loads; application totals remain with the coordinator census.

Restored saved candidate 1324c3530c in the task worktree. The retained B at that commit keeps its indexed refusal: 16,777,217 processed instructions, stack 424 B, stop B18537 at P0x33d8, str x0, [sp, #72]. Its one diagnostic was run on Spark1 using a fresh destination and port; driver 1852079 and guest 1852087 completed and uploaded. This capture adds instruction evidence beside the retained verdict.

The native CFG from the retained proof object traces x0 at P0x33d8 to the bpf_map_lookup_elem call at P0x3218, directly or through mov x19,x0 at P0x3334 and mov x0,x19 at P0x3344 around memset. Source analysis records aliases[0]=False and ghost[0]=False at the store. The generated store B18531 sees map_value(data_filter_lpm, key size 4, value size 260) at all 123 captured visits. The tag is fixed at 6. B18535 reads fp-200 as eight exact packed-word values in 123 visits. The changing nibbles are slots 2,13,14,15; slot 9 is 11 at all 123 visits before it is overwritten with 6. B18539 sees seven packed-word values in 122 visits after the mask. This localizes the retained tag-state distinctions to the shared tag word, rather than alternatives of x0's type at the store.

The candidate gives stack word 9 its own complete tag word beside the already independent return tag. The other packed tags, every tag value, and the native memory accesses keep their semantics. The tag storage changes from 40 to 48 bytes for the request's 400-byte native stack. The restored copy-tail and bit-test chain is retained. This follows kprog/docs/design.md's faithful-interpreter sentence; no post-verification transformation was added.

Validation: actual tag-set/get macros passed 51,200 updates and 2,560,000 sibling checks across all 50 slots and all 16 tag values. All 50 restored bit-test selection cases passed. Generation runs with its own 6 GiB limit; the guest load driver is outside that limit.
Executable instruction slots: {"old_instruction_slots": 26177, "new_instruction_slots": 26703}.
bsame.py: different: rel .relkprobe/trusted sec kprobe/trusted
Index claim exit: 1 (0 retained, 1 reserved, 3 busy).
Actual first-load result: {"key": "arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY", "app": "tracee", "entry": "vfs_writev_magic_return", "rc": 2, "status": "refused"}
Checker summary: /workspaces/kprog-raw/aframe151/result/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY.log.gz	refused	B9785	BPF program is too large. Processed 16777217 insn	processed=16777217	stack=424

Exact next step: inspect the new indexed refusal in result/ and map its first instruction with retained BTF rows. Restore this saved candidate through wt.sh for the next measured change. Do not repeat its ordinary load.
Generation exit 0; driver PID 552450; expected output /workspaces/kprog-raw/aframe151/generation.rc and gen/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY/trusted_arm64.bpf.o; expected generation finish by 05:55Z.
Upload-server PID 557574; result archive /workspaces/kprog-raw/aframe151/aframe151-batch-151-result.tar.gz.
Spark driver PID from relay: 1854117.
Worktree /var/tmp/kprog-worktrees/kprog-aframe151 was created near 05:28Z; land or save-and-drop by 08:28Z.
Raw evidence and scripts: /workspaces/kprog-raw/aframe151/. Diagnostic archive: aframe151-diagnostic-result.tar.gz (full-state.log.gz retained there and in diagnostic/). No timing or paper work.
