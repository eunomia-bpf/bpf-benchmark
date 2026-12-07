aframe325: predecessor frame result collected; numeric-SP source traced.

Commits: receipt only; no new production commit and no landing. Existing candidate a9f19c6664 plus 3fce29ab4b remains saved from aframe324.

Counts before -> after: Tracee 140/169 -> 140/169; post-HZ4h1r 0/1 -> 0/1. Other applications were outside this task's scope.

Predecessor driver 1877516 finished. Candidate a9f19c6664 with fixture commit 3fce29ab4b has one 528 B frame, rounded chain 544 B: 240 allocation bytes and 280 spill bytes. The recorded bsame comparison was different. It stayed unloaded because the rounded chain exceeds 512 B. No new claim or load ran.

Retained verdict: ba172398b5 B refused at B98937 / P+0x1430 after 9,229 processed instructions. The retained log was summarized with vlog.py; its checker message is R2 type=scalar expected=fp, pkt, pkt_meta, map_key, map_value, mem, ringbuf_mem, buf, trusted_ptr_. The retained acceptance counts stay as recorded.

Instruction evidence: aframe324 final IR %34 is the single volatile kprog_unspecified_input read at generated source line 177, native P+0x0 (sub sp, sp, #288). ARM64_SIM_L_STACK_BASE_INTO caches NATIVE_LAB_INPUT_SP in __a64_numeric_sp. The value has 636 SSA uses, with outer native origins P+0xcdc for 309 and P+0x18a8 for 176. The preceding aframe323 MIR records one store and 600 reloads at -248. These are separate IR/MIR observations. P+0xcdc is ldp x11,x12,[x0,#48], not the definition of that cached numeric-SP input.

Blocker: the proposed source reload lacks an equivalence relation. stock_native_input.h declares a volatile read from an external mutable scalar object; it provides no invariant equating a later read with the cached entry value. The native x0 payload load likewise has no established equality to numeric SP. Replacing uses with either read would change the lowering's semantics. The original entry read and its uses were preserved.

Exact next step: inspect the 88 B __a64_stack_tag allocation and its live ranges around the capture at P+0xcdc; reduce simulator stack storage by at least 16 frame bytes while keeping the cached numeric SP. Generate only post-HZ4h1r with the new task worktree's gen.py, compare with aframe324's B using bsame.py, record an over-limit chain unloaded, otherwise claim and load a changed B once. Land on a named-request gain.

Cleanup: aframe325 inspection worktree saved to /workspaces/kprog-raw/worktrees-saved/kprog-aframe325-20261207T185043Z and removed. Raw predecessor outputs remain. No background jobs or relay requests were started.
