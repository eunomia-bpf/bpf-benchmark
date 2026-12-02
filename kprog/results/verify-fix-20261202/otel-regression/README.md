# OTel regression (4 programs) and tail-call refusals, x86 per-program verification, 2026-12-02 (run 01:05Z to 02:10Z)

Tool: `kprog/verify` (gen.py: B on the host per recorded P; run_guest.sh + verify_guest.py + verify_b: one stock-verifier load per program in an x86 guest on the kprog kernel; `inner_shapes.py` map-in-map templates). Requests: the 14 OTel programs of x86_kvm_corpus_20261201_143228_292165 (`req-otel.tsv` under /workspaces/kprog-raw/verify-fix-20261202-otel/). Raw B objects and verdict dirs stay there (gen-*, verd-*); verdict logs are in `logs/`. Per-program rows of every variant: `verdicts.tsv`.

## Counts (OTel, accepted / 14)

| Generator | Accepted |
|---|---:|
| verify-separate-20261201 (HEAD 8524c5a7a7 at that time) | 2 |
| packet-bounds of c4c0275fa3 on the generator sources of 01:10Z (hotspot not generated: clang -E error in the scratch run) | 5 (of 13 generated) |
| packet-bounds of b74cb46908, same sources | 2 |
| HEAD 13fc4267d6, committed sources only (scratch tree of `git show HEAD`, packet-bounds built from HEAD's packet_bounds_ir.cpp) | 6 |
| HEAD 13fc4267d6 working tree | 6 |

The six accepted at HEAD: tracepoint__sched_process_free, perf_unwind_php, perf_unwind_hotspot, perf_unwind_v8, perf_unwind_dotnet, perf_unwind_native (the same six the 2026-12-01 c4c0275fa3 run accepted).

## Bisect

- hotspot, v8, dotnet, native were accepted with the packet-bounds of c4c0275fa3 and refused with the packet-bounds of b74cb46908, on identical other sources. b74cb46908 deleted `launder_arena_differences` (and the index launder). The refusal there: `r4 = *(u64 *)(r10 -96); r4 -= r5` with r5 = the .bss.kprog_stack map value, "math between map_value pointer and register with unbounded min value" (v8 dvpaJS insn 25082; the instruction sequence at 25079-25086 computes the subtraction, then tests the tag at 25085).
- HEAD sources plus only the difference pass accepted all four (`logs/verd-E.tar.gz`, diagnostic, not committed).
- Commit 0364ec053b (x86 B: scalar stack spills keep their verifier range; pointer differences stay on their own path; packet_bounds_ir.cpp anchors a 64-bit subtraction with a pointer subtrahend on its CFG path whatever the minuend) accepts the four at HEAD without the launder pass. No production change was needed or made in this task; the HEAD verdicts above are the check.

## The 4 `R1 type=scalar expected=ctx` tail-call refusals

hotspot, v8, dotnet: accepted at HEAD (above). perl (4MUfKG): at HEAD refused earlier, at `10652: r1 = *(u64 *)(r1 +0)`, "R1 invalid mem access 'scalar'": the group of raw loads from a scalar kernel pointer (otel-refusals-20261201 group 1; commit 88b2cd4253 records it as P-side).
Diagnostic (not committed, `diagnostic-kernel-load-route.patch`, 3 macro edits in x86_sim_local_bpf.h): loads whose tag is neither stack, context, packet nor map go through `bpf_probe_read_kernel`. With it perl is accepted, so no tail-call refusal remains below the scalar load (the first diagnostic that routed all loads, stack ones too, stopped at `R1 type=scalar expected=ctx` at 44982; that variant is not the one above). Same diagnostic over the 14: accepted 12 (tracepoint__sched_process_free, perl, php, python, read_task_struct, hotspot, v8, stop, native_tracer_entry, custom__generic, dotnet, native); refused: perf_unwind_ruby ("R0 invalid mem access 'scalar'", store through address 0) and perf_go_labels ("R1 unbounded memory access"). `logs/verd-D2.tar.gz`.

## Other applications

Not rerun here: the generator was not changed by this task; 0364ec053b's own message records 86 of 86 previously accepted Tracee/Tetragon/BCC/Cilium programs still accepted.
