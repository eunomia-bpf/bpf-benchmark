Copy/fill frame investigation, round 112

The round-111 pipeline completed with exit 0, both generation exits 0, and both driver exits 0. post-fg2gAp and post-vGBOlO at source 9a5369f651f74b45a009ab7ec74140da79ff3ed0 compare same with round 109 under bsame.py: d1172bbfcb3249966679032b1569a8193ea3e884cc2dafa49ef128820716169d. Read-only index lookups retain refused for both. No claim or load was repeated. Both frames remain 520 bytes, with a zero-byte .text frame. No production change was made or landed in this round.

Current-object instruction evidence records 1,030 accesses to offset -520. The first is B364, an eight-byte store of R3. Its nearest line record is the P0x176 conditional transfer, following native P0x174 test edx,edx. The retained refusal processed 328 instructions. This frame refusal remains the first cause; the later P0x4466-P0x446f tail is unchanged.

The retained round-106 packed machine input has a 65-cell interference clique among 183 eligible cells. Both degree ordering and saturation ordering use 65 colors. Its deepest pre-layout cell is 345, serialized as frame cell 64 at -520. Applying source 9a5369f651 to the retained round-106 before.mir also produces 520 bytes; the deepest resulting cell is 348, with 1,081 references and 442 stores. That diagnostic B differs from round 111 in executable bytes and relocations, so these cell identifiers and the clique describe their archived diagnostic inputs, not the current request's exact machine representation. The full instruction and graph evidence is retained in /workspaces/kprog-raw/copyhelper112/.

An in-memory interval-fact probe added recognition of unsigned LDB32 and LDH32 results. It produced identical lowering records and identical machine IR on that archived input, still 520 bytes. No production edit was carried from this probe. Completed diagnostic compiler products were removed after their summaries and machine evidence were retained; raw data remains.

One diagnostic generation is running for post-fg2gAp from the unchanged copyhelper111 worktree, using its kprog/verify/gen.py and preserving compiler intermediates. Driver PID: 485546. Log: /workspaces/kprog-raw/copyhelper112/retain-generation.log. Exit file: retain-generation.exit. Output: diagnostic-gen/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp/. Intermediates: /var/tmp/kprog-tmp/copyhelper112/generation/. Expected finish about 2026-12-06 04:50 UTC, estimated from the preceding 584-second generation. It performs no load. The candidate worktree remains available to that running generation; its deadline is 07:05 UTC. Completed diagnostic PIDs 481229, 482312, 483929 and 487019 each recorded exit 0.

Retained counts before -> after, without a census refresh:
- Named x86 Tetragon: 0/2 -> 0/2.
- Copy/fill cohort: 33/43 -> 33/43.
- x86 Tracee: 7/8 -> 7/8.
- arm64 Tracee: 26/31 -> 26/31.
- Named arm64 Tetragon: 0/2 -> 0/2.

Exact next step: after retain-generation.exit exists, inspect gen.json and compare the diagnostic request B against round 111 with bsame.py; same retains refused with no claim or load. Preserve the current before/packed MIR as compressed evidence, run prologepilog on that exact packed MIR, and map the -520 frame allocation back to its pre-layout declaration and reaching definitions. Remove or reconstruct one proven private lifetime that causes its extra eight bytes. Keep the source unchanged until this running generation has completed so its source identity remains coherent. Then commit a candidate in copyhelper111, generate only the two still-refused requests, compare each against retained B, and use one indexed first load only for changed B without a retained verdict. Land through wt.sh only when the named requests gain; otherwise preserve/drop the candidate before 07:05 UTC. If the frame fits and the processing limit remains, the retained P0x4466-P0x446f byte-tail measurement supplies the next lowering target.

Blockers: current frame 520 exceeds 512; the exact current machine representation is being retained by the running generation. The no-waiting rule ends this session with that PID and next action recorded. No acceptance or measured result was withdrawn.
