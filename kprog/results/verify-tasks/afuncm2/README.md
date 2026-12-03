# arm64 whole-word packed-tag candidate

One candidate generated five B objects and loaded each once in one KVM guest on spark-9773. The candidate changes two production lines: volatile whole-word pointers in ARM64_SIM_L_TAG_SET and ARM64_SIM_L_SCALAR_STACK_INVALIDATE. Register lifetimes and tag meanings retain the generation base 91594c824c2cf5005447f0d231e774d7395ae17d. The candidate follows kprog/docs/design.md's faithful interpreter and ordinary stock-verifier safety analysis.

| Application, named scope | Before accepted / loaded | Candidate accepted / loaded |
|---|---:|---:|
| Cilium, post-PifVKb | 0/1 | 1/1 |
| Tracee, post-HXZjsk, post-7wxpvs, post-HV0meE, post-NseALb | 1/4 | 2/4 |

The coordinator census supplies whole-application counts. No production change lands: two of the four previously refused requests gain acceptance; the task's all-four condition remains unmet. The worktree is dropped and its diff saved; candidate.patch and provenance.json retain the precise candidate identity. No timing run was made.

The first action on returned logs was vlog.py. post-PifVKb is accepted with 4252 processed instructions and stack 248; post-HXZjsk with 260144 and 368; post-NseALb stays accepted with 391508 and 480. post-7wxpvs is refused at B18283 with R2 max value outside the allowed memory range, 10704 processed, stack 392. post-HV0meE is refused at B19455 with R3 min value outside the allowed memory range, 51397 processed, stack 408.

post-7wxpvs: B18229 loads a u16; B18258 copies it and B18259 shifts the copy by 8. B18276 bounds that shifted copy at 124. B18278 adds the original register, still bounded at 65535 in the checker's state, to event_data_map. B18279 adds 137; B18283's byte store is refused at maximum offset 65672 for a 32536-byte map. The B debug lines are 3750 and 3756.

post-HV0meE: B19449 compares the byte-copy index with 4095. B19455 reads .bss.kprog_stack at index+88. At index 167 the read reaches byte 255; B19467 increments to 168, and the next read reaches byte 256 of the 256-byte arena and is refused. The trace retains MAP_VALUE=6 at fp-192 and RETURN=10 at byte 6 of fp-184. B debug lines are 2618 and 2750. Neither remaining range refusal is classified as a P defect or a translation defect in this step.

All loads use verification-tool commit c6db3ef927932077af2c9cbe7b9507c483d222f9. provenance.json records per-file commits, input and tool hashes, and the arm64 kernel hash. evidence.tar.gz contains full new checker logs, guest completion and kernel identity, generation records, patch and short register/branch/object windows. Raw objects remain under /workspaces/kprog-raw/afuncm2/gen. The guest completed all five loads and powered down.

Exact next step and start files are in result.md: read the native proof and source reconstruction at those four debug lines, using the saved candidate and retained B, to determine whether the range information is missing from the translation or the native program lacks a sufficient bound. Preserve genuine refusals. Continue in a new task worktree; unchanged B needs no reload.
