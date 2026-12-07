aframe324: final projection localization implemented; per-request generation in progress.

Commits:
- a9f19c6664 Localize final arm64 projections to reduce spill live ranges (production and fixture; prerequisite capture lowering restored with current changes merged).
- 3fce29ab4b Exercise projection magnitudes alongside observable stores (fixture).

Saved-IR measurements: ordinary sinking 544 B (240 allocation + 304 spill bytes). Local constant projections 528 B (240 allocation + 280 spill bytes; alignment accounts for the frame difference). Including constant comparisons also measured 528 B, with 284 spill bytes; the simpler projection pass is the production candidate. The final 32-input fixture preserves outputs and observable memory effects. Native memory reads and their order are preserved; clones retain original arithmetic flags.

Instruction evidence: P+0xcdc is ldp x11,x12,[x0,#48], source line 17889; P+0x18a8 is mov x8,x10, source line 33245. In aframe323, spill slot -248 originates in a single entry volatile kprog_unspecified_input load and has 600 reloads, including 283 at P+0xcdc and 176 at P+0x18a8. The entry read remains unchanged.

Retained verdict: ba172398b5 B refused at B98937 / P+0x1430 after 9,229 processed, frames 480/16 B, rounded chain 512 B. cb7c51db88 B has frame/chain 544 B and stayed unloaded. No new load has run in this session so far.

Counts before -> after: Tracee 140/169 -> 140/169; post-HZ4h1r 0/1 -> 0/1. Other applications retain their receipts.

Background: driver PID 1877516; generation PID 1877643. Output /workspaces/kprog-raw/aframe324/generated/, generation.log, new-frames.log, comparison.txt, generated-checks.json and completion.json. Expected finish approximately 2026-12-07 18:34 UTC. Worktree /var/tmp/kprog-worktrees/kprog-aframe324; its production candidate commits remain in the shared object store. No timing jobs.

Exact next step: Read /workspaces/kprog-raw/aframe324/completion.json after driver PID 1877516 exits. The driver records generated frames, compares B with aframe323 using bsame.py, and leaves chains above 512 B unloaded and saves/drops the worktree. If a changed in-limit B was claimed and dispatched, collect aframe324-000-result.tar.gz with collect.py, summarize its checker log with coordinator/tools/vlog.py, map a refusal with map_refusal.py, and land only on a named-request gain. Reuse an indexed or identical-B verdict without another claim or load. If over limit, inspect generated frame-object-comparison.json and reduce the remaining long live ranges at P+0xcdc/P+0x18a8; retain the entry volatile unspecified input value.
