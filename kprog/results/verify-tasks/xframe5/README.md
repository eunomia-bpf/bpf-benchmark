# xframe5 auxiliary liveness diagnosis

The post-039emL layout step measures the remaining 15 unknown-read sites and traces the auxiliary values live at the peak. Production source base: 0957309999f57999438348f2b794b154f02bff47 plus the unchanged xframe4 candidate (4 files, 175 additions and 25 deletions, retained as candidate.patch). Verification tool commit: c6db3ef927932077af2c9cbe7b9507c483d222f9; tree: 4bab618b8750593eaf1f2ca06a03853834558849. This step generated zero B and performed zero stock-verifier loads.

| Application | Named | Before accepted | Before refused | Before generation errors | After accepted on master | After refused on master | After generation errors on master |
|---|---:|---:|---:|---:|---:|---:|---:|
| tetragon | 51 | 0 | 50 | 1 | 0 | 50 | 1 |
| tracee | 9 | 0 | 9 | 0 | 0 | 9 | 0 |

These are the retained cohort census outcomes. All 60 requests remain pending a production frame-reducing candidate. The full request list is /workspaces/kprog-raw/xframe/requests.tsv.

The 3589-node layout has 29 logical words, 29 physical cells, 15 unknown reads and 19 unknown writes. Its baseline simultaneous-liveness peak is 29 at 1503 nodes. In a diagnostic variant which omits the unknown reads entirely, physical cells remain 29; peak liveness becomes 23 at 33 nodes. This variant measures the allocator and is not used to generate or load B.

The first such peak is request-local PC 0x1573. The 23 live word offsets are -384, -376, -368, -360, -352, -280, -264, -240, -160, -152, -136, -120, -112, -104, -96, -64, -56, -48, -40, -32, -24, -16 and -8. live-values.json records their stores and a subsequent read reached along CFG edges without a current-analysis kill. The complete paths and access sets are retained in raw live-witnesses.json and accesses.json.

Six words (-48 through -8) are entry pushes of rbx, r12, r13, r14, r15 and rbp, read by the exit pops at 0x3aa8..0x3ab1. Other values span helpers: at 0x1543 rbp is spilled to -112 and reloaded at 0x1652; at 0x1552 rax is spilled to -64 and used at 0x15f6 and 0x167b. Both lifetimes span the lookups at 0x1584 and 0x15a9. native-excerpts.txt retains those instructions.

The 19 unknown writes consist of ten inner-map lookup sites, two string-read helpers, six indexed byte stores and one memset. The current analysis treats these as possible writes of every auxiliary representative. The simulator distinguishes representative writes from tag invalidation: X86_SIM_L_SV_CLEAR_ONE only changes a tag; X86_SIM_L_STACK_VALUES_ERASE invalidates touched tags before an optional SAVE or SAVE_IMM. A known partial store also invalidates the prior whole-cell tag, while the candidate records a liveness kill only for an aligned full-width store.

Diagnostic variants quantify these distinctions. Omitting all unknown effects gives 26 cells. Adding 45 aligned partial-MOV kill sites to that variant gives 23. Keeping unknown reads omitted, adding those partial kills and removing only 18 unknown writes that correspond to lookup/raw-helper/byte-register effects gives 25 cells. The remaining unknown indexed immediate-byte write at 0x3979 can save a narrow constant. These are allocation experiments, not verified production transformations. No frame-size or acceptance gain is claimed.

The retained xframe3 stock log was summarized with coordinator/tools/vlog.py: post-039emL refused at B1, invalid write to stack R10 off=-552 size=8, processed 2 instructions. Its register/path excerpt is in the xframe3 receipt. That B was not loaded again.

Python syntax and candidate whitespace checks passed. The unchanged candidate worktree was dropped and saved to /workspaces/kprog-raw/worktrees-saved/kprog-xframe5-20261203T070526Z/. Raw outputs are /workspaces/kprog-raw/xframe5/.

Next: create the next task worktree and apply candidate.patch. Start at x86_abi.py remember_stack_write, remember_stack_region and helper effects, together with x86_sim_local_bpf.h X86_SIM_L_STACK_VALUES_ERASE/SAVE/SAVE_IMM. Separate physical representative writes from tag-only invalidations; model definite partial-store invalidation as a kill while retaining real reads and unknown representative writes. Recompute the layout with actual effects. Supply actual inner-map shapes for the ten lookup keys when needed; do not substitute the diagnostic omissions for known ranges. Then generate and load a newly changed post-039emL once when its actual frame is at most 512 bytes, followed by the remaining 59 requests. The blocker remains 29-cell production allocation; no external runtime blocker was observed.
