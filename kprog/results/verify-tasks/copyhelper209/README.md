Copy count interval at saved cursor addition

Candidate 7e9c731a60 keeps the certified remaining-count identity adjacent to the typed cursor addition. It follows the design sentence “交给 stock eBPF verifier 做它平常那套安全分析”. The inherited copy/context candidate is db23e963c8, carrying b57d316b38 onto master 9b80f01436. Neither candidate has landed.

The copyhelper208 pipeline exited 0. Both objects differ from the retained copyhelper207 objects under executable comparison. post-fg2gAp received one new stock-checker load: B at b57d316b38 refused at B10100 after 3,447,757 processed instructions, reported stack 488+0; entry frame offset 480 B. post-vGBOlO reused that indexed refusal with zero additional loads. Both named requests remain refused. The loads used verification source b57d316b38. No completed claim or load was repeated.

The d49ffc61fe line table maps B10100 to generated C11496, native P0x10b0, mov rcx,QWORD PTR [rsp+0x60]. Its verdict remains refused after 3,447,924 processed, stack 488+0. The b57d316b38 line table maps B10100 to C11495 at the same native instruction. Both mappings were reconstructed from their respective committed renderers in memory and their retained native proof objects; no object was regenerated or loaded for mapping. The instruction evidence records the mapping excerpts. B at 4dafebaa2e remains refused at B41594 / P0x853 (bpf_tail_call), after 4,925,200 processed.

Measured cause: B10099 reloads the remaining count from .bss.kprog_stac+8 as scalar(); B10100 adds it to the saved buffer_heap_map pointer. The earlier modulo 4097 occurred before a map-backed spill and its interval no longer reaches the addition. The existing all-path native relation proves remaining in [0,4096]. Candidate 7e9c731a60 reapplies that identity together with the typed addition in adjacent instructions. Native memory operations, values, type guards and flags remain. No runtime refusal was added.

Validation: 16,388 modular arithmetic identity cases, emitted immediate-modulo/add adjacency checked after BPF compilation, Python syntax and git diff --check. check.py retains the focused validation. The source delta is seven insertions and one deletion across the lowering and its freeze record.

Pipeline PID 1363488 started around 09:07Z. It generates only post-fg2gAp and post-vGBOlO at 7e9c731a60, compares against copyhelper208 with bsame.py, and loads only changed, reserved objects once. Retained/same/busy decisions stop before loading. The generation processes alone have the 6 GiB limit; guest loads run outside it. Expected completion is approximately 09:25Z, subject to generation progress. Outputs: /workspaces/kprog-raw/copyhelper209/pipeline.exit, loads/load-decisions-post-*.json and loads/loads-post-*.results.json. No candidate verdict is claimed while it runs.

Counts before -> recorded after: named x86 Tetragon 0/2 -> 0/2; copy/fill cohort 33/43 -> 33/43; x86 Tracee 7/8 -> 7/8. Acceptance counts change only after a candidate lands.

The copyhelper208 worktree was saved to /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper208-20261207T090523Z and removed. Candidate 7e9c731a60 is committed in /var/tmp/kprog-worktrees/kprog-copyhelper209, created 09:05:23Z. Land or save/drop it by 11:35Z (hard TTL 12:05Z). Raw logs and native proof objects remain on /workspaces.

Exact next step: after PID 1363488 exits, read pipeline.exit and the decision/result files once; summarize each actual new load with coordinator/tools/vlog.py. Map any new first refusal using that object's line table and the 7e9c731a60 renderer. Do not repeat a completed claim or load. On a named gain, land with bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh land copyhelper209. Otherwise record the measured cause and save/drop copyhelper209. Commit the verdict receipt through csub/commit.sh. Remove /var/tmp/kprog-tmp/copyhelper209 compiler intermediates after generation and instruction evidence are complete.

Blockers: no external blocker. Candidate generation and its first verdict are running; this session ends under the no-wait rule.
