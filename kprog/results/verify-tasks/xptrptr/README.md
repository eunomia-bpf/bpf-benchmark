# Tracee post-jFjsww: stack-address hoist and map extent

Baseline source: `1cf2ba037550d7507f11ce20a6fcd2260204a696`. Verification-tool source: `508fd438b146880fc4b7de0b44b8087745cb7257`. Raw artifacts: `/workspaces/kprog-raw/xptrptr/`; exact object/input hashes are in `artifacts-manifest.json`. Three B artifacts were generated and two first loads performed. One candidate is byte-identical to baseline and reuses its verdict. Both actual loads were claimed and added to the shared verdict index. Zero production changes landed.

## P and first refusal

The census at `252f7ed9822c22cf9d1bf84ffff1127d948164e3` records B26313, `R5 pointer += pointer prohibited`, after 889 processed instructions. Its B is `/workspaces/kprog-raw/xcensus18/gen/x86_kvm_corpus_20261201_143829_608812-post-jFjsww/trusted_x86.bpf.o`; its retained log is `/workspaces/kprog-raw/xcensus16/verdicts-20261204T011931Z/x86_kvm_corpus_20261201_143829_608812-post-jFjsww.log.gz`.

Fresh baseline B differs from the census B and is refused at B26343, `r1 += r5`, after 926 processed instructions, stack 440. R1 is `task_info_map` value +52; R5 is `.bss.kprog_stack`. `baseline-refusal.txt` preserves the register/branch window.

P at 0x1f39 is `movzx esi,BYTE PTR [rdx+rcx*1]`. P loads RDX from a saved stack slot, adds 52 at 0x1f0a, and compares its loop count with 4095 at 0x1f28. The simulator's existing STACK-tag arm reads through its private stack arena; its MAP_VALUE arm reads the original map address. LLVM loop strength reduction hoists the STACK-only address into the preheader: `%scevgep = getelementptr i8, ptr @__x86_sim_stack_arena, i64 %25654`. The address formation loses its type-arm control dependence. The checker needs the existing fact that this addition occurs only with a scalar STACK offset; pointer-plus-pointer on the MAP_VALUE path is correctly declined. `P-read.txt`, `original-stack-arm.txt` and `hoisted-stack-address.txt` connect the native read, guarded LLVM expression and final machine input. A diagnostic recompile produced canonically identical baseline B with bsame.py.

## Candidates and resulting refusal

`candidate.patch` adds an empty register barrier inside the existing STACK arm of `x86_sim_inline_fault_load`. The shaping pipeline's `normalize_live_integer_identities` converts that tied integer template to a freeze. The candidate produces the same B digest `94a54f64e4e6c0d9bbfb89a555fd152073099b31367f18cc256d3847ecde0004` as baseline and retains its refusal with zero loads.

`candidate2.patch` uses a BPF 64-bit identity move inside that arm: four added lines including comment and preprocessor guards. It preserves the offset bits, existing branch, read width, zero-byte exit and recovery behavior, following the design's faithful, no-sanitization interpreter contract. This different B received one first load. After 730051 processed instructions, stack 440, B26488 is refused: `r4 = *(u8 *)(r3 +0)`, `invalid access to map value, value_size=200 off=200 size=1`, `R3 min value is outside of the allowed memory range`.

At that instruction R9/R1 is `task_info_map` +52 and R8 is 148; B26487 adds them. No zero byte has terminated that path. Offset 200 lies outside the 200-byte map value. The loop's 4095 count bound does not establish an in-map access. The checker requires an index within the remaining 148 bytes or an earlier terminating byte; the retained state supplies neither. This concrete map-extent refusal remains recorded. The unlanded patch adds no check or assertion to manufacture that fact. Every refusal stays with its own B and log.

## Counts and delivery

The named request remains Tracee 0 accepted / 1 refused. `application-counts.tsv` preserves the pinned census reference before/after: BCC 25/0, Cilium 50/14, Katran 1/0, OTel 11/3, Tetragon 50/66, Tracee 88/75 accepted/refused, with 2 Tracee generation errors. These are the reference population's counts, not a new current-master census. This task lands zero production changes and changes none of those recorded counts. It runs zero timing experiments.

`git diff --check` passed. wt.sh saved the production patch under `/workspaces/kprog-raw/worktrees-saved/kprog-xptrptr-20261204T061354Z/` and removed the worktree. The frozen production path was not opened and no hook was bypassed. All task background processes finished.

## Next step

Keep post-jFjsww refused for the observed map extent. A separately assigned native fault-recovery/map-extent translation audit starts at P 0x1f39 with `P-read.txt`, `candidate2-refusal.txt`, `candidate2-B-refusal.txt`, `candidate2.patch`, `context.json` and the exact retained B in `artifacts-manifest.json`. Determine whether an existing native branch provides an additional extent fact or whether this is an inherent stock-checker restriction of the native recovered read. A generator change needs an accepted B and affected-program acceptance preservation before landing. Unchanged retained B keep their verdicts. No load is pending.
