# arm64 Tetragon map contract resolved

Repository source inspected: 05870ef016d85e64beef279cb4fad6088c00d822.
Kernel source inspected: 7647a62dea39f0515785a55c1afd64ba8b1456bf.
Retained load verification-tool commit: 7af777daa2130dff6b77289e410a0e3e1cdbb473.
Production changes: 0 lines. New B generations: 0. New loads: 0.

| Application scope | Before accepted | After retained accepted |
| --- | ---: | ---: |
| Tetragon 14 targets | 0/14 | 0/14 |
| Tetragon targets plus post-EeZd6b | 1/15 | 1/15 |
| Tetragon whole application | census-owned | census-owned |

baseline-vlog.tsv and candidate-vlog.tsv were freshly generated with vlog.py.
Each of the 14 retained baseline loads refused at B10693 after 16777217
processed instructions. post-EeZd6b retains acceptance, processed=3538959.
Only post-5sOQk2 and post-BvRFVA have retained narrow-stack candidate loads:
B6501, processed=7153, math between map_value pointer and 4294967168 is
not allowed. The other 12 have no candidate load. per-request.tsv preserves
these measured verdicts separately from their common-input diagnosis.

## Decision: the field can change between P0x3e0 and P0x4ec

The definition and retained metadata specify process_call_heap as a
PERCPU_ARRAY: one entry, key size 4, value size 25632, map_flags=0.
The field is at map-value offset 25616. verify_guest.py creates a writable
map fd and leaves this map unfrozen. Its source matches the retained
load tool commit. input-identity.tsv freshly hashes all 15 native and
metadata inputs; the 14 target pairs are identical, with prog_type=2
(KPROBE). The map contract and native instruction evidence apply to each
of those requests, recorded individually in per-request.tsv.

For a classic arm64 breakpoint kprobe, debug_exception_enter explicitly
disables preemption, and the breakpoint handler invokes its pre-handler.
The tracing path calls trace_call_bpf, whose per-CPU bpf_prog_active guard
suppresses nested tracing programs. The kprobe-multi runner documents
migration prevention by the graph tracer, checks cant_sleep, and uses
the same per-CPU recursion guard. These mechanisms restrict execution
on the running CPU; none locks the map against another CPU's syscall.
The retained metadata establishes the program type, not which attach
mechanism a later application uses. The decision holds for both paths.

A holder of a writable map fd may invoke BPF_MAP_UPDATE_ELEM on another
CPU. With flags=0 the ordinary PERCPU_ARRAY update iterates all possible
CPU slots and copies into each. The current program's slot is included.
map_get_sys_perms permits writes for the unfrozen writable fd. RCU read
locks in the updater and program are not a mutual-exclusion write lock.
maybe_wait_bpf_programs is called after the update, and its body waits
only for HASH_OF_MAPS and ARRAY_OF_MAPS; it performs no wait for this map.
Thus even nonpreemptible execution does not establish exclusive ownership.

Other tracing programs can access this shared map if supplied the same
map object, but this conclusion requires no nested program or additional
BPF writer: the ordinary userspace update path alone is sufficient. No
claim is made that the application actually issued a concurrent update.
This step inspects semantics and retained logs; it performs no concurrent
update, native execution or new stock-verifier load.

## Per-request P-side range obstruction

The native CFG from aloopexit10 establishes P0x3e0 as the sole local
reaching store, writing 4096. P0x4ec nevertheless performs an actual
external map load. With an allowed observed u32 value of 9, P0x4f0
subtracts 10 in W24, yielding 0xffffffff. P0x4fc signed GT is false;
P0x50c reaches P0x9f8. P0x9f8/P0xa04 select W19=0xffffff80, zero-extended
to X19=4294967168. P0xaf8 adds X19 to X23, the buffer_heap_map pointer.
The native branches leading there supply no upper bound that excludes
that scalar. P-slices.txt and scalar-arithmetic.txt record the arithmetic.
refusal-registers.txt shows the corresponding retained B6501 state:
R6 is buffer_heap_map+4096, R2=0xffffff80, followed by R6+=R2 and refusal.
This is a native/checker-policy range obstruction, with no assertion of
an observed native memory-safety failure. The 14 baseline B10693 complexity
refusals retain their original measured cause.

The task's P-side completion condition is satisfied for all 14 identical
target inputs. A map-load replacement with the dominating value 4096
would remove a permitted observation. The ordinary mutable-map load must
remain. P is frozen, so its missing bound remains recorded per request.
There is no production candidate to land and no worktree was created.

## Exact next step

Proceed to the separate post-Z9ztjU B3939 2048-iteration byte-copy-loop
problem named by the task prompt. Start with its retained verifier log
(one-line vlog.py summary followed by refusal register/branch context),
then its request.native.o and generated B. Retained log: /workspaces/kprog-raw/aloopexit4/verdicts/arm64_qemu_corpus_19700101_000003_665543-post-Z9ztjU.log.gz. Exact native input: /workspaces/repository/corpus/results/arm64_qemu_corpus_19700101_000003_665543/details/shim-logs/kprog-verdicts/post-Z9ztjU/generated/request.native.o.
Exact metadata: /workspaces/repository/corpus/results/arm64_qemu_corpus_19700101_000003_665543/details/shim-logs/kprog-verdicts/post-Z9ztjU/metadata.json.
Locate its requests.tsv row before generating a changed B.
The private-stack candidate remains independently unlanded at
/workspaces/kprog-raw/aloopexit8/candidate.patch. The proposal to forward
an external map load is closed by this contract decision. Whole-application counts stay with
the coordinator census. Raw evidence: /workspaces/kprog-raw/aloopexit12/.
