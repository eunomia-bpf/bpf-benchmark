# arm64 Tracee helper-result typing

Retained candidate d5a1d62a9f: Tracee named cohort accepted 0/3, refused 3/3. All three refusals occur at B281 after 253 processed instructions. The log tracks R2 as ptr_pt_regs(off=280), and the shared helper declares a scalar argument. The lowering of bpf_task_pt_regs uses the scalar-result macro.

The next step preserves this helper result as a pointer, generates the three named requests, compares retained objects and loads each changed object once. Application totals remain with the coordinator census. Raw evidence: /workspaces/kprog-raw/agenerr16/before.json.
