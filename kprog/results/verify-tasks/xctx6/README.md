# Context memory load PHI diagnosis

Run: /workspaces/kprog-raw/xctx6/, 2026-12-03 13:04-13:10Z. Source d0389dc983e535253de17a5ad2bd09ec0ffb1ba9 plus candidate.patch. Verification utility: c6db3ef927932077af2c9cbe7b9507c483d222f9. No production change landed.

The candidate extends memory_access_typing::canonical_context_loads to the exact inline-assembly load forms of kprog_x86_mem_load, preserving width, side effects and constant context displacement. Local packet-bounds compilation and git diff --check passed. Nine B objects generated successfully. bsame.py reports all nine canonically identical to their xctx5 B; all retained verdicts stay in force with zero additional loads. The candidate has 28 production additions and 10 removals and is saved as candidate.patch. wt.sh drop saved the worktree under /workspaces/kprog-raw/worktrees-saved/kprog-xctx6-20261203T130937Z and removed it.

| Application | Assigned accepted before | Assigned accepted after | Prior census plus retained task transitions |
|---|---:|---:|---:|
| bcc | 1/1 | 1/1 | 25/25 |
| tracee | 6/13 | 6/13 | 45/165 |

Retained application overlay: cilium 57/64, katran 1/1, otel 12/14, tetragon 50/116, bcc 25/25, tracee 45/165; total 190/385 before and after. These are the cited 20261203T1140Z census plus xctx5 transitions, not a new master census. Seven previously accepted assigned B remain canonically identical. No newly accepted program, no accepted program lost, no new stock-verifier load.

post-hA2pHC remains refused at B20713, modified ctx R3 off=96, processed 7859, stack 392. Its P instruction is +0xd41 cmpq $0,0x60(%r15). post-sx7JR4 remains refused at B17304, modified ctx R3 off=112, processed 7293, stack 344; P+0xc89 addq 0x70(%r15),%rcx. instruction-evidence.txt retains both native instructions and refusing branch/register neighborhoods. Both remain B-side open.

The reconstructed post-hA2pHC frontend makes the next defect explicit. In frontend-neighborhood.txt, %17978 tests context tag %16828 == 1. Its true arm %17990 forms %17992 = GEP %17988,96; %18001 merges this pointer with @kprog_unspecified_input from %17997, and %18003 performs the volatile i64 load. The actual context path reaches this ordinary LoadInst. The inline-assembly load %17996 is on the other arm. Thus extending the inline-assembly collector alone has no effect on this refusal. The original context pointer also crosses %17988, a PHI of the original simulated register %16826 and a stack projection %17986 chosen under tag==4. The current recursive proof does not resolve these pointer PHIs with their path facts.

Exact next step: create a fresh task worktree at master and start at kprog/x86/packet_bounds_ir.cpp:memory_access_typing::canonical_context_loads, tagged_context_offset and guarded_context_tag. Carry the existing context-tag edge facts through the two pointer PHIs, or express the load separately on its existing incoming edges, preserving the native branches, the unspecified-input observation and the access width. Use post-hA2pHC's frontend-neighborhood.txt and instruction-evidence.txt as the starting evidence, then trace the corresponding post-sx7JR4 load. The collector-only candidate is saved evidence; it produced the same B. Compare new B against /workspaces/kprog-raw/xctx6/gen/<run>-<post>/trusted_x86.bpf.o; load each changed B once, retain same-B verdicts.

The remaining helper-argument programs are post-3EJcuD (B156320 perf_event_output, processed 46486), post-71y6fh (B4978 perf_event_output, processed 494979), post-dn41Tr (B202236 tail_call, processed 27483), post-oQtfDS (B88867 get_stackid, processed 110766), and post-l8qdMM (B17909 map_update_elem, processed 15424). Their retained checker neighborhoods are in pending-neighborhoods.txt; they were not generated or loaded in this step and still need their P instruction and provenance trace. No P-side refusal is claimed.

Raw generation records, full frontend command records, all generated B/proof objects and scripts remain under the run directory. Rebuildable frontend intermediates were removed after the instruction excerpts were saved. No task worktree or task process remains. No operational blocker.
