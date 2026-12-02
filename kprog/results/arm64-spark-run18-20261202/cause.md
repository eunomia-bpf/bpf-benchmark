# Run 18 arm64 guest oops: numeric helper calls retained in linked P

The four applications' historical P objects call helpers through numeric BPF helper IDs. Root i-prev's native-link preserves those register-indirect calls. At the recorded call sites, P therefore branches to address 1 (OTel, Cilium, Katran) or 14 (Tetragon). Those addresses reproduce every logged PC and LR exactly. This is a mismatch between the historical P helper representation and the current linker's named-helper binding.

Read-only analysis on 2026-12-02 used the retained root at /workspaces/kprog-raw/arm64-root-i-prev-20261202, its own arm64 native-link under userspace emulation, and CPUs 16-19. The accompanying [cause-link.txt](cause-link.txt) retains object hashes, proof relocations, linked disassembly, ABI metadata, and exact-offset checks. Production files, kernels and application objects were read. Four proof links and four kernel-mode links completed; each application's recorded two oops and zero post-REJIT results remain as recorded.

## Per-application call sites

All blob offsets below are relative to the start of linked P. The native wrapper adds 0x34 bytes before P. BLR sets LR to its next instruction, so the logged offset is 0x34 + blob call offset + 4.

| App | P object and full entry symbol | Original .text call address | Linked P call | Numeric target and intended helper | Logged LR |
|---|---|---:|---|---|---:|
| OTel | otelcol-ebpf-profiler.native.o: read_task_struct | 0x584a8 (entry + 0x28) | +0x28: blr x8 | x8 = 1; bpf_map_lookup_elem(system_analysis, &key) | +0x60 |
| Cilium | bpf_xdp.native.o: cil_xdp_entry | 0x5334 (entry + 0x94) | +0x94: blr x8 | x8 = 1; bpf_map_lookup_elem(cilium_xdp_scratch, &key) | +0xcc |
| Tetragon | bpf_exit_v511.native.o: event_exit_acct_process | 0x1c (entry + 0x1c) | +0x1c: blr x8 | x8 = 14; bpf_get_current_pid_tgid() | +0x54 |
| Katran | balancer.native.o: balancer_ingress | 0x1a0 (entry + 0x50) | +0x50: blr x20 | x20 = 1; bpf_map_lookup_elem(stats, &key), key = 0x210 | +0x88 |

- OTel loads w8 = 1 at blob +0x18 and calls x8 at +0x28; cause-link.txt:35-39. The map's relocations are at +0x14/+0x24; cause-link.txt:81-82. Both phase logs have PC 1, LR +0x60 and x8 = 1 at lines 11-12 and 21.
- Cilium loads w8 = 1 at +0x84 and calls x8 at +0x94; cause-link.txt:246-250. The corresponding map relocations name cilium_xdp_scratch at +0x88/+0x90; cause-link.txt:269-270. This is the lookup whose result is followed by a store to value +24, rather than the earlier cilium_percpu_trace_id lookup. Both phase logs have PC 1, LR +0xcc and x8 = 1 at lines 11-12 and 21.
- Tetragon loads w8 = 14 at +0x14 and calls x8 at +0x1c; cause-link.txt:400-402. The root's tetragon/manifest.json:586-590 selects bpf_exit_v511.native.o for event_exit_acct. Both phase logs have PC 14, LR +0x54 and x8 = 14 at lines 11-12 and 21. The first map lookup follows this call.
- Katran loads w20 = 1 at +0x44 and calls x20 at +0x50; cause-link.txt:962-965. The stats map relocations are at +0x3c/+0x4c; cause-link.txt:997-998. Both phase logs have PC 1, LR +0x88 and x20 = 1 at lines 12-13 and 18. The BLR target is x20; x8 holds the stats key, 0x210.

The phase logs are the eight existing files in [logs/](logs/), named by application, timestamp and stats0/stats1 in [README.md](README.md). Each contains the same application's offsets and helper target in both phases.

## Binding path and the representation mismatch

Source pointers in this section refer to repository commit 5aac302f8b5727f564252445d048fffe06724447, the source commit in ../bench-path-diff-20261201/root-i-build/result.json:5. The inspected linker source at 0d53de76a21e1bdea6214d92db949e1180c47901 has the same cited code. The retained root's binary hashes are native-link ee0b05a27c8c07fd021d2266ff91608ebb940c424cf5b508a3b499886d8d166d and libnative_loader.so 691b851b2ffe94fa36a243387b01454c71aa88c1db7155790c6e80ada5fd1715.

1. kprog/libnativeloader/src/native_loader.cpp:3100-3173 invokes native-link first in proof mode on the manifest's P entry, then in kernel mode on that proof with a link plan. native_loader_link_schema.hpp:134-138 supplies helper names and kallsyms addresses; :165-170 supplies map names for later pointer patching.
2. kprog/x86/native_lab/native_link/src/main.rs:2373-2507 binds named helper calls carried by R_AARCH64_CALL26. In particular, :2437-2477 uses the named bpf_map_lookup_elem call and its map identity to select a map-specific binding.
3. Each crashing instruction is BLR to a register containing an immediate helper ID. It has no CALL26 relocation, helper symbol or map-call-site binding. Its preceding map address does have R_AARCH64_ADR_GOT_PAGE (311) and R_AARCH64_LD64_GOT_LO12_NC (312) relocations. Those bind the map argument in x0, independently of the numeric BLR target.
4. main.rs:2572-2576 handles an existing BLR only by forgetting caller-saved map identities. The ordinary emission at :2699-2700 copies the instruction. The immediate ID and BLR survive both passes, as the root's actual binary output shows in cause-link.txt. Supplying real helper addresses or map shapes cannot bind these particular calls because they have no named call relocation.
5. The historical linker matched the historical P representation: at bd6fae74be, native-sim/x86/native_lab/native_link/src/main.rs:3065-3118 discovers the numeric helper ID for a BLR, maps it to a helper name and emits a bound helper call in kernel mode. Its src/x86.rs:134 and :147 map 1 to bpf_map_lookup_elem and 14 to bpf_get_current_pid_tgid. Root i-prev carries the current linker instead, as ../arm64-root-i-prev-20261202/README.md:25 records. The current P recipe expresses helpers as named calls through vendor/bpf/native-helpers.h:14-25 and :99-100; the historical P objects used in run 18 have the numeric form shown above.

## Wrapper offsets and register convention

In kernel submodule 7647a62dea39f0515785a55c1afd64ba8b1456bf, arch/arm64/net/bpf_jit_comp.c:2119-2123 builds the prologue then copies linked P immediately after it. build_prologue at :563-589, prepare_bpf_tail_call_cnt at :369-372, native callee-register saves at :443-449, and the stack-base move at :616-617 account for 13 instructions with BTI off and PAC on: two entry instructions, PACIASP, FP/LR push and FP move, two tail-counter instructions, five callee-register pushes, and one stack-base move. That is 0x34 bytes. The loader's arm64 schema records these BTI/PAC settings at native_loader_link_schema.hpp:128-130.

The four LR calculations are 0x34 + 0x28 + 4 = 0x60; 0x34 + 0x94 + 4 = 0xcc; 0x34 + 0x1c + 4 = 0x54; and 0x34 + 0x50 + 4 = 0x88. A separate size cross-check matches each logged program size: linked blob bytes plus wrapper/return overhead 0x6c gives 0x3378, 0x3f0, 0x3e8 and 0x1f08 respectively. See cause-link.txt:1123-1127.

All four complete input objects have zero instruction lines using x26 or w26. The logs show x26 pointing at the tail-counter stack slot. The crashing call instructions use x8 or x20 loaded directly with their numeric ID; the call target is already determined before any helper executes.

## Scope of the offline check and next work

The earlier link check counted 211/211 successful links for these four applications using stand-in helper and map addresses (../arm64-root-i-prev-20261202/README.md:29-33). The four entry links here likewise complete and retain their numeric calls. Link completion establishes that the linker emitted a blob; the emitted instructions expose the helper-binding mismatch.

The next implementation task is to make the historical application computation and the current native helper ABI agree, through compatible helper representation and binding. The implementation can then undergo per-program generation and stock-checker loading with kprog/verify, including the remaining programs in each affected application, followed by the separately authorized arm64 execution work. This analysis changes no compiler, verifier, loader or runtime behavior and supplies no new timing or verifier-acceptance count. The guest's complete live link plan and linked memory dump are absent from the retained logs; the branch-target diagnosis uses the retained binary output, exact LR and size matches, and the logged target registers.
