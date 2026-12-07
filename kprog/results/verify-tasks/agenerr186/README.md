Tracee post-xKDiTz: zero-extended native copied byte

Production candidate 195408164f2340b77fa40740aaf9a236944ee819 restores a8e1c77233 on current master and keeps W18 as a zero-extended 32-bit scalar separate from the 64-bit memory-read scratch. Native values, ordered byte accesses, both exits and flags are preserved. Fourteen focused semantic tests pass. Design sentence: I is a faithful 1:1 translation of native semantics without additional checks (kprog/docs/design.md:429).

B at a8e1c77233 was refused at the processing limit after 16,777,217 instructions: B63880 is the .text helper return, caller B35462/P0x30b0. The rounded chain was 448 B. The preceding B at 9674a6d70a was refused at B43295/P0x3d4c after 16,777,217 instructions. Their indexed verdicts remain. This task takes the single permitted diagnostic of a8e1c77233; capture status: complete. B42488/P0x3da8: 96 call records; differing values fp-8,R0,fp-368,R8. B43397/P0x3ec4: 94 call records; differing values fp-8,R0,fp-360,R8. B53893/P0x4b7c: 81 call records; differing values R9,fp-8,R0,fp-360. 

Current candidate state: complete; request status: refused; rounded chain: 448 B. Comparison, claim and per-B result: records.json. Verification source: 195408164f2340b77fa40740aaf9a236944ee819.
/workspaces/kprog-raw/agenerr186/results/agenerr186-000/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz.log.gz	refused	B51637	BPF program is too large. Processed 16777217 insn	processed=16777217	stack=392+0

Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Other applications retain their recorded counts; none generated or loaded.
Production status: committed candidate; pipeline-state.json records landing/drop.
NEXT: Read instruction-evidence.json and the agenerr185 capture comparison in native-value-comparison.json. If this new B reached the processing limit, take its single permitted diagnostic, map the heaviest head and differing native values, then change the measured value in a fresh task worktree. Keep both indexed refusals; do not repeat either ordinary load.
Background PIDs: {"pipeline": 1909011}. Generation normally finishes within 15 minutes; relay load within 5 minutes of dispatch. Expected outputs: /workspaces/kprog-raw/agenerr186/generate.done, static-frame.json, records.json, agenerr186-000-result.tar.gz, collection.done, diagnostic.done, native-value-comparison.json.
Blockers: named request remains refused.
