# arm64 saved-return tag diagnosis

The retained post-PifVKb and post-HXZjsk refusals arise after a neighboring tag update loses the stock checker's knowledge of their saved RETURN tag. This step reads the existing B objects, proof P objects and checker traces. It generates zero B objects, performs zero loads and zero timing runs, and changes zero production lines.

| Application and named scope | Before accepted / loaded | After accepted / loaded |
|---|---:|---:|
| Cilium, post-PifVKb | 0/1 | 0/1 |
| Tracee, post-HXZjsk | 0/1 | 0/1 |

The coordinator census supplies whole-application counts. The retained loads used verification-tool commit c6db3ef927932077af2c9cbe7b9507c483d222f9. The existing source identities are 553665f5692e7436f6907ca61b73061c1e9dbb6a for post-PifVKb and e0c678616dc8a1dcefbd5347e945d01896bc792e for post-HXZjsk. provenance.json records the object, proof, generation-record and log hashes. Both retained source versions include db3677492b.

## Checker and ELF evidence

The first action on the logs was coordinator/tools/vlog.py:

- post-PifVKb: refused B2561, invalid func unknown#-1, processed 1419, stack 248.
- post-HXZjsk: refused B35062, invalid func unknown#-1, processed 15918, stack 416.

Both instructions have bytes `85 00 00 00 ff ff ff ff`: BPF_CALL with src_reg=0 and immediate=-1. Neither has a relocation or a callee symbol. post-PifVKb is in section tc at byte offset 0x5008; post-HXZjsk is in kprobe/trusted at 0x447b0. They are literal inline assembly from ARM64_SIM_L_UNSUPPORTED_OPCODE, reached through ARM64_SIM_L_REJECT_PC in ARM64_SIM_A64_RET_TO. The literal call implementation dates to c2bc992503b. These instructions are unrelated to a missing relocation or the static byte-copy routine changed by e2acbd78ac.

Historical generator and ABI modules were read from Git into memory to reconstruct source windows from retained proof P. DWARF line 468 for post-PifVKb is its native 0x200 ret; line 4195 for post-HXZjsk is its native 0x1414 ret. No compiler output was regenerated.

## post-PifVKb

P allocates 192 bytes, saves x30 at [sp,#112] at native 0x8, restores it at 0x1f8, releases the frame and returns at 0x200. B46 spills the packed tag word at fp-136 as 0x0b0a000b00000000; byte 6 is RETURN=10, representing the saved x30 at stack offset 112.

P 0x3f8 stores x8 at [sp,#80], a different architectural word. Its tag update is B640, `*(u8 *)(r10-134)=11`, changing byte 2 of that packed word to SAVED_SCALAR. The checker records fp-136=mmmmmmmm. B651 reloads scalar(), so byte 6 loses its known value. B2153-B2170 explore a zero tag; B2558 has R2=0, and B2559 takes the edge to B2561. The native payload at offset 80 does not overlap the saved x30 payload at offset 112.

## post-HXZjsk

P allocates 240 bytes, saves x30 at [sp,#160] at native 0x8, restores it at 0x140c and returns at 0x1414. Before B8510, fp-160 is still the known packed tag word 0x0a00000000, with RETURN in byte 4. Native 0x74c stores x9 at [sp,#128]. Its B8510 tag update writes byte 0 of fp-160 as 11. The checker records fp-160=mmmmmmm11; B8545 reloads scalar(). The untouched byte 4 loses its known value. B34558-B34575 explore a zero tag; B35059 has R2=0, and B35060 takes the edge to B35062.

## Source attribution and next step

Commit db3677492b removes volatile from ARM64_SIM_L_TAG_SET's complete-word read/modify/write pointer. The observed narrow stores implement that tag update. This source attribution and the first-loss instruction evidence identify the representation defect; no parent/candidate generation or load comparison was performed in this step. The same defect is independently recorded for post-7wxpvs in verify-tasks/aptradd13.

Exact next step: start from kprog/arm64/arm64_sim_local_bpf.h, ARM64_SIM_L_TAG_SET and ARM64_SIM_L_SCALAR_STACK_INVALIDATE. Preserve complete-word checker-visible tag updates, including constant SAVED_SCALAR writes, with the same architectural bytes and tag semantics. Inspect newly generated B for these two requests and load each once with the standard checker. Retain the return refusal for genuinely incorrect targets. The design sentence followed by that prospective change is kprog/docs/design.md: the faithful interpreter is a pure translator and its specialized eBPF is handed to the stock verifier for ordinary safety analysis. Land on acceptance gain with none lost among the named requests.

The afuncm1 worktree started at 54e63940a6. It was dropped after this diagnosis. No task process or guest remains. The remaining dependency is a changed B generation/load comparison. Begin with evidence.tar.gz's checker, object, return-source and source-history windows and requests.tsv; raw evidence is /workspaces/kprog-raw/afuncm1/.
