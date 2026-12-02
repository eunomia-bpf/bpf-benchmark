# vfmem: refusal group "min value is outside of the allowed memory range" (89 Tracee programs), x86, 2026-12-02

Cause: the verification tool created the outer map of each map-in-map (type 13, `*_version` maps of Tracee) with a stub inner map (array, key 4, value 4, 1 entry). Tracee's `events_map_version` inner map is a hash map with value size 64 (`events_map`, `event_config_t`); the programs read `value+8`, size 8, from the inner lookup result. The verifier's first error was `invalid access to map value, value_size=4 off=8 size=8` / `R1 min value is outside of the allowed memory range`. B carried the access of P; the generator is unchanged (design: B models P, kernel-owned inner template, kprog/docs/design.md and `declarations()` comment "Ordinary post reuses the live outer-map fd; its kernel-owned inner template is authoritative").

Change (tool only): `kprog/verify/inner_shapes.py` reads the inner-map definitions (`__array(values, inner_t)`) from the BTF of the application's BPF object (`vendor/repos/tracee/dist/tracee.bpf.o`) and `verify_guest.py` creates each outer map with that template when `VERIFY_INNER_SHAPES` names the JSON (`tracee-inner-shapes.json`; Tracee: events_map_version inner = hash, key 4, value 64, 794 entries). `run_guest.sh` takes MEM, VCPUS, CPUS and the shapes file as environment.

Run: 167 Tracee requests with P, B of the earlier generation (`verify-separate-20261201/gen`, unchanged), 1 guest (8 GB, CPUs 8-11, 4 loads at once), about 60 s. Verdicts: `verdicts-tracee.tar`, `verdicts.tsv`, `groups.md`; raw copy `/workspaces/kprog-raw/verify-fix-20261202/verdicts-tracee/`.

| | before | after |
|---|---:|---:|
| Tracee accepted | 17 / 167 | 17 / 167 (same 17 programs) |
| "min value is outside of the allowed memory range" | 89 | 1 |
| Tracee refused with another first error | 61 | 149 |

The 88 programs left the group and stop at later errors (`group2-before-after.tsv`: math between map_value pointer and register with unbounded min value 50, tried to subtract pointer from scalar 12, invalid mem access 'scalar' 16, expected=fp/pkt/map... 4, modified ctx ptr 2, expected=ctx 1 (other groups: vfscalar, vfmapval)). The other 77 Tracee programs, 17 accepted, did not change status.

Remaining one: `lkm_seeker_proc_tail` (post-Sx01ES), insn 219 `r5 = *(u8 *)(r5 +0)` at stack-map offset 248 of value size 248: a byte-copy loop (source stack+192, index up to 0x3f, exits on a zero byte) whose index reaches 56 reads 192+56 = 248. The access is P's own (P reads above its 248-byte frame); recorded as P-side.

Not run: the other applications (Tetragon, OTel, Katran also have map-in-map maps; their inner shapes were not supplied, so their runs are unchanged with the stub).
