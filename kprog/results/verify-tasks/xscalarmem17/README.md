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
