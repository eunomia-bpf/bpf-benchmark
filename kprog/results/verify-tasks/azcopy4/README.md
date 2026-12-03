# arm64 Tetragon mutable-map range diagnosis and control load

Inspected repository: 560e2f4cb7f21dccd5624697df549aa3799078a2.
Kernel: 7647a62dea39f0515785a55c1afd64ba8b1456bf.
Load-script verification-tool commit: c6db3ef927932077af2c9cbe7b9507c483d222f9.
verify_b.cpp source is identified in verify-b-source.txt; its current log
wrapper is linked with --wrap=bpf_prog_load. build.sh and build-identity.txt
record the exact build and linked archives. Production changes: 0 lines.
New B generations: 0. New stock loads: 1, post-EeZd6b on spark-9773.

| Tetragon scope | Before accepted | After accepted |
| --- | ---: | ---: |
| post-Z9ztjU | 0/1 | 0/1 retained |
| post-EeZd6b | 1/1 baseline | 1/1 candidate with current load tool |
| Named programs | 1/2 | 1/2 |
| Whole application | census-owned | census-owned |

The original post-Z9ztjU baseline refused at B3939 after 16777217
processed instructions. The retained azcopy3 candidate refuses at B3573:
math between map_value pointer and 4294967168 is not allowed; processed
2168, stack 336. Its B was not loaded again. The previous post-EeZd6b
candidate load returned ENOSPC with the old binary. This task changed the
load-tool binary and loaded that candidate once: accepted, processed
4063106, stack 48. The wrapper reports capacity=536870912 and
required=179772983. The previous baseline acceptance processed 3538959.
Every run retains its own record. B-identity.txt confirms identical candidate
B bytes before and after this load-tool change. The guest powered off.

## post-Z9ztjU is a P-side range obstruction

P-slices.txt uses ELF addresses with symbol base 0xe30. The map is
execve_msg_heap_map, not the process_call_heap of aloopexit12 (2241865de3).
Its metadata and source define a writable PERCPU_ARRAY with one entry,
key size 4, value size 6224, map_flags=0. P0xb0 (ELF 0xee0) stores 4096
at value offset 0x1840=6208. P0x1bc (ELF 0xfec) reloads that external
field. The per-CPU update contract diagnosed in aloopexit12 applies to
this map as well: an ordinary writable-fd update on another CPU can copy
into every possible CPU slot, including the current program's slot.
The load tool creates this map writable and leaves it unfrozen. Its
metadata records prog_type=5. No map lock excludes that observation.
map-contract-evidence.txt preserves the source and kernel update path.
No concurrent update or native memory-safety failure was observed here.

For permitted reload=9, P0x1c0 subtracts 10 in W24, yielding 0xffffffff.
P0x1cc signed GT is false; P0x1dc reaches P0x6c8. There, SUBS/CSEL
at P0x6c8/P0x6d4 put 0xffffff80 in W25, hence X25=4294967168.
P0x7c8 (ELF 0x15f8) adds X25 to X23, the buffer_heap_map+4096
pointer. The preceding 255-byte copy does not bound X25. The native
branch path supplies no bound that excludes this value.

B-value-trace.txt independently records the matching checker path:
B439 reloads an unknown u32 from execve_msg_heap+6208; B452 selects
R9=9; B458 gives 0xffffffff; B2843 subtracts 127, giving 0xffffff80;
B2852 spills it to fp-296; B3568 reloads it; B3573 adds it to R6,
which is buffer_heap_map+4096. Thus this operand is P's own value,
not a scalar range lost from a private stack store. Replacing the map
reload with the earlier 4096 would remove a permitted P observation.
P is frozen; this native/checker-policy obstruction remains recorded.
The original B3939 complexity verdict keeps its original measured cause.

## Closure and next step

The retained candidate preserves post-EeZd6b acceptance and provides no
post-Z9ztjU gain. No production change lands. The clean build-only worktree
was dropped; the azcopy3 candidate remains in its existing saved patch.
The named P-side diagnosis and control-load steps are complete. The next
coordinator action is to close post-Z9ztjU as P-side and select the next
independent request from the current census. Start from this README,
P-slices.txt, B-value-trace.txt and the per-request control verdict.
Raw data and build products: /workspaces/kprog-raw/azcopy4/.
