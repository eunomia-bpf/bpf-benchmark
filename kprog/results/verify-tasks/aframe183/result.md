aframe183 completed aframe180 collection at aa16b20cc85dd01d59865685080d5d5ba25441ab.
Production commits: none. Receipt commit: see git log -- kprog/results/verify-tasks/aframe183.
15 first loads refused; 2 retained refusals reused; 1 generation error. All 14 batches collected. No B regenerated or loaded in aframe183.
Counts before -> after: BCC 23/23 -> 23/23; Cilium 28/28 -> 28/28; Katran 1/1 -> 1/1; OTel 6/13 -> 6/13; Tetragon 66/115 -> 66/115; Tracee 137/169 -> 137/169; all 261/349 -> 261/349.
17 refusals have retained B/P source-anchor mappings with exact matching source lines; 15 interval bounds, 2 processing limits. post-Lm0pa5 frontend O2 returned -6 with LLVM out of memory.
Exact next step: Use instruction-evidence.json and source-map.json to assign the 15 interval-bound refusals to their recorded BTF source anchors; investigate processing-state growth for post-HZ4h1r at B22095 / P0x3840 and post-t69qvy at B7581 / P0x1a34. Continue bounded frontend allocation work for post-Lm0pa5: opt-18 function(simplifycfg),default<O2> reported out of memory under the generation-only 6 GiB bound. Make each compiler change in a fresh task worktree, generate only named requests without retained acceptance, compare with the recorded B, and load a different, newly reserved B once. post-xKDiTz remains outside this cohort under agenerr12.
No verification jobs remain. Predecessor listener PID 108476 remains owned by aframe180, with no scheduled end. Mapping PID 137912 exited.
Blockers: post-Lm0pa5 frontend allocation; post-xKDiTz excluded under agenerr12. No collection blocker.
