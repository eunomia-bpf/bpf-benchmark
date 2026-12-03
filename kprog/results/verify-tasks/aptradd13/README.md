# Tracee packed-tag partial-spill diagnosis

The two aptradd12 first refusals are traced to B-side loss of saved tag information. Both retain their refusals. This step reads the existing objects and checker traces, reconstructs generated source for debug-line attribution, and checks the candidate comparison immediate encoding. It performs zero B generations, zero checker loads and zero timing runs. No production change lands.

| Application and scope | Before | After this diagnosis |
|---|---|---|
| Tracee, post-7wxpvs and post-HV0meE | 0 accepted / 2 refused | 0 accepted / 2 refused; retained aptradd12 verdicts |
| Tracee, inherited 44-request checkpoint | 0 accepted / 39 refused / 5 generation errors | 0 accepted / 39 refused / 5 generation errors; unchanged |

Whole-application counts remain with the coordinator census. This is a diagnosis of two requests rather than a new census.

## Checker summaries

The summaries were taken with coordinator/tools/vlog.py before tracing register state.

- post-7wxpvs: refused B9977, invalid func unknown#-1, 9583 processed, stack 432.
- post-HV0meE: refused B12691, R2 min value is outside of the allowed memory range, 5152 processed, stack 432. The preceding checker line is invalid access to map value, value_size=256 off=276 size=260.

## post-7wxpvs: return provenance lost by a neighboring tag update

B9977 byte address 0x137c8 maps through the retained object's DWARF to generated source line 5167, ARM64_SIM_A64_RET_TO, representing P instruction 0x1894: ret. The -1 call is the simulator's return-provenance refusal path; P has a return instruction rather than a helper -1 call.

P allocates 240 bytes at 0x8, saves x30 at [sp,#160] with stp at 0x10, restores it with ldp at 0x1888, releases the frame at 0x188c and returns at 0x1894. Its saved x30 tag is RETURN=10. In the explored B path, B11204 still spills the packed tag word at fp-168 as 0xa00000000: RETURN occupies byte 4 of this word.

P 0xcdc: str x9,[sp,#128] updates a different architectural stack word. Its corresponding tag update is B11474: *(u8 *)(r10-168)=11, tagged SAVED_SCALAR. The checker changes the complete 8-byte spill description from the known word to mmmmmmm11. B11533 reloads fp-168 as scalar(), losing the unchanged RETURN byte. Later B9319 reloads the now-unknown packed word, B9427-B9428 extract its byte 4, and B9480-B9484 explore a zero tag. B9975 consequently takes the edge to B9977.

The architectural payload store at native offset 128 does not overlap the saved x30 payload at offset 160. The loss occurs in B's packed shadow metadata because a byte write destroys the checker-visible full-word spill. Preserve the saved return's type representation; keep the return refusal for genuinely incorrect return targets.

## post-HV0meE: map pointer reinterpreted as stack after partial spill

B12691 byte address 0x18c98 maps to generated source line 2242, the wrapper for P 0xa64: bl bpf_map_lookup_elem. P obtains a proc_info_map value at 0x15c, saves x0 at [sp,#64] at 0x160, reloads it at 0xa58 and adds 20 at 0xa60 for the lookup key. The recorded proc_info_map value is 368 bytes; the eventual inner-map key is 260 bytes. This native value-relative access ends at byte 280.

The saved slot64 tag is MAP_VALUE=6. B9568 spills its packed tag word at fp-192 as 0xb000006. P 0x420: str x8,[sp,#88] updates a separate stack word. Its B9694 tag update is *(u8 *)(r10-189)=11, changing byte 3 of that packed word while byte 0 should remain 6. The checker marks fp-192 mmmmmmmm. B9889 reloads scalar(), B9890 copies that value to fp-224, and the packed scalar-invalidation arithmetic later propagates the lost information. B9978 is the first subsequent full-word spill with an unknown value at fp-192.

B12618 sees the saved tag word bounded only by 0xffffff. B12635 reads slot64's raw payload and B12637 extracts an unconstrained tag byte. B12657 explores tag STACK=4, leading to B12665-B12668 constructing .bss.kprog_stack+276. That stack representation cannot hold the 260-byte key in the 256-byte arena, and B12691 is correctly refused. The spurious stack interpretation is introduced by B metadata precision loss, rather than the native map-value-relative instruction at 0xa60.

## Candidate LIMIT width

Candidate 8a85193bad's ARM64_SIM_A64_SLICE_BRANCH compares a 64-bit register with an immediate while its matcher admits unsigned 32-bit limits. The standalone assembler check in limit-width.s emits 31999 as immediate 0x00007cff, 2147483648 as immediate 0x80000000 printed as -0x80000000, and 4294967294 as immediate 0xfffffffe printed as -0x2. The latter values are signed 32-bit immediates in a 64-bit comparison. The named requests use LIMIT=31999, which fits the positive immediate range. A follow-up implementing the generic matcher must preserve the unsigned 32-bit comparison for the admitted upper limits; the current upper-half encoding needs correction before landing that generalized macro.

## Provenance and next step

The retained B came from candidate 8a85193bad. Its verification-tool commits are gen.py c6db3ef927932077af2c9cbe7b9507c483d222f9, verify_guest.py 8991e944c9c63730bac0b60e84d43ad8ffc7a415 and verify_b.cpp 270188eed92fbcc3152e253a90ba61b86371f2b1. The kernel SHA-256 is 0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265. This step uses no new verification-tool build. provenance.json records the input hashes and inherited tool/source hashes.

The aptradd13 worktree started at 7db40aa091 and applied the retained candidate.patch. A diff against 8a85193bad for both modified generator files was empty. Reconstructed source windows match the retained debug line numbers. The worktree was dropped after diagnosis; its diff was saved at /workspaces/kprog-raw/worktrees-saved/kprog-aptradd13-20261203T063015Z. No task process or guest remains.

Exact next step: start from kprog/arm64/arm64_sim_local_bpf.h, specifically ARM64_SIM_L_TAG_WORD_PTR, ARM64_SIM_L_TAG_SET, and ARM64_SIM_L_SCALAR_STACK_INVALIDATE. Preserve complete-word tag spills when updating a byte, including constant SAVED_SCALAR updates; inspect the newly emitted B for narrow writes into those packed words. Retain the identical architectural memory and tag-update semantics. Then generate both named requests from that changed worktree and load each once, keeping the standard checker unchanged. Resolve the LIMIT upper-half comparison at the same candidate boundary. Land only on acceptance gain with none lost among the named requests. The relevant design sentence is kprog/docs/design.md: ????? ISA ?????? I (???????????).

Start with evidence.tar.gz's partial-spills.txt, native-windows.txt, source-windows.txt, first-loss-arithmetic.txt, return-first-loss-arithmetic.txt and limit-width.txt. Raw paths are /workspaces/kprog-raw/aptradd13 and /workspaces/kprog-raw/aptradd12/gen. Remaining blocker: no changed B has been generated or accepted after this newly isolated representation defect.
