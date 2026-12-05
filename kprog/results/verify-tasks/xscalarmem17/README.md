OTel post-p6cqdZ is accepted at landed source 610307a5d7 (generated as 5db8bd71fc): 5,022 processed instructions, 248-byte stack. Named application cohort: OTel 0/1 -> 1/1 accepted. Whole-application counts remain the coordinator census responsibility.

Production commits: 62deeaf701 Preserve native perf-event context loads and public helper arguments; 610307a5d7 Keep public perf-event context identity for helper arguments. Final production diff: +10 lines in kprog/x86/trusted_specializer.py. Tests added: zero. Both commits landed through wt.sh land and were pushed; the task worktree was removed.

P0xe preserves the entry context in rbx. P0x329 loads the native context regs pointer; P0x32c reads regs+160. The renderer had replaced P0x329 with CTX_FIXED_LOAD(ctx,0,64), using the public context even when the initial native register had a physical typed context. Candidate16b B433 consequently read a scalar public register value; B442 refused its dereference. Guest-image BTF defines bpf_perf_event_data_kern.regs at +0 as bpf_user_pt_regs_t *, a typedef of struct pt_regs. The standard bpf_cast_to_kern_ctx implementation returns its input address unchanged. Native context loads now use the cast's kernel type; register identity and helper inputs retain the public context representation of that same address. The kernel and source program have no changes.

The inherited candidate was regenerated once for source inspection and compared same with candidate16b, retaining its refusal without a load. B generated at 724f556dd3 (landed as 62deeaf701) compares different and was loaded once: B434 yields ptr_pt_regs; checking then refused B1964 because bpf_tail_call received trusted_ptr instead of ctx (585 processed instructions, 256-byte stack). B generated at 5db8bd71fc (landed as 610307a5d7) compares different and was loaded once; its accepted verdict is recorded above. Both claims were added to the shared verdict index and released. Each earlier B keeps its own verdict.

records.json binds all three generated B to their comparisons, generation manifests, source revisions and verdicts. source-evidence.json retains guest-image BTF, kernel projection and cast excerpts, P instructions and focused checker states. verification-tools.json records the unchanged kprog/verify sources and verify-b identity. Raw output is /workspaces/kprog-raw/xscalarmem17/. Compressed load logs are retained alongside this receipt. git diff --check passed on the final production diff. No performance runs occurred.

Exact next step: the coordinator census should count post-p6cqdZ accepted at 610307a5d7 using candidate2 and its retained index record, with no regeneration or reload. This task is complete. Blockers: none. Running task generation/load jobs: none. Compiler intermediates have been removed.

## Six-request continuation at 123f142fa3

The earlier post-p6cqdZ acceptance and its landed commits remain recorded above. The following counts concern the new six-request cohort only.

# Six x86 scalar-memory refusal sites

Generation source: 123f142fa3. All six named requests generated successfully. All six compare as same with their sregen1 retained B using bsame.py. The retained refused verdicts stay with those B; there were zero new loads, zero claims and zero production changes.

| Application | Named accepted before | Named accepted after |
| --- | --- | --- |
| Cilium | 0/5 | 0/5 |
| OTel | 0/1 | 0/1 |

These are task-cohort counts. Whole-application counts belong to the coordinator census.

The register at every reported refusal is R0=0, created by X86_SIM_L_ARCHITECTURAL_FAULT. Its store through zero preserves the native architectural-fault path. No pointer spill or context-pointer projection causes these six refusals. The source instruction is unsigned native division with a zero divisor permitted by the recorded checker state.

Cilium post-PuYq2a, post-a8QccF and post-jh6Quu map B2145 to P0xc96 (div ecx). post-e5xyPj and post-m1VTfF map B2054 to P0xdcd (div ecx). Each divisor is a 16-bit read at service-map value+4 after bpf_get_prandom_u32. The relevant map is cilium_lb4_services_v2, type 1, flags 128, 12-byte value. An earlier nonzero service-count test exists in P; the refusal concerns a later read. This session establishes neither a pointer-type defect nor a universal stability contract between those reads.

OTel post-Odott1 maps B2896 to P0xa95 (div rsi). P0xa81 reads the byte at ruby_procs value+35. B2885 reads that byte; B2894 follows its zero branch. The map is type 1, flags 0, 40-byte value. The quotient high half is zero. A zero divisor reaches the native divide-fault arm. No nonzero field invariant is supplied by the recorded map metadata. This is a different request and source site from xscalarmem16 post-p6cqdZ.

records.json pins the six current objects and retained verdict logs. evidence.json retains focused P, generated-source and B excerpts, source-header hashes, map declarations and the fault-arm definition. Reconstructed source-line mappings use each retained native proof object and the unchanged current generator. Raw output and generated objects are under /workspaces/kprog-raw/xscalarmem17/. Generation processes alone used the 6 GiB address-space limit. No timing work was performed.
