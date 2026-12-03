# Context load edge-distribution candidate

Source: a64f0bcea4e1413ccabfc4b158a982f634bf9535 plus candidate.patch. Verification utility: c6db3ef927932077af2c9cbe7b9507c483d222f9. Run: /workspaces/kprog-raw/xctx7/, 2026-12-03. Production changes landed: zero.

One candidate adds existing tag-equality edge reasoning and distributes a first-in-block pointer-PHI load into unconditional incoming blocks. The candidate contains 57 production additions and 4 removals. The local packet-bounds compilation and git diff --check passed. Nine requests generated successfully; canonical object comparison against xctx6 reports nine same, zero different. Seven accepted requests retain acceptance; the two refused requests retain refusal. There were zero new stock-verifier loads, zero gains and zero losses. The candidate was dropped and saved under /workspaces/kprog-raw/worktrees-saved/kprog-xctx7-20261203T131820Z.

| Application | Assigned accepted before | Assigned accepted after | Retained application overlay before | Retained application overlay after |
|---|---:|---:|---:|---:|
| bcc | 1/1 | 1/1 | 25/25 | 25/25 |
| tracee | 6/13 | 6/13 | 45/165 | 45/165 |
| cilium | outside assigned set | outside assigned set | 57/64 | 57/64 |
| katran | outside assigned set | outside assigned set | 1/1 | 1/1 |
| otel | outside assigned set | outside assigned set | 12/14 | 12/14 |
| tetragon | outside assigned set | outside assigned set | 50/116 | 50/116 |

Total retained overlay: 190/385 before and after. This is xctx6's retained overlay from the 20261203T1140Z census plus xctx5 transitions, not a new master census. Five pending helper-argument requests were not generated or loaded in this step.

post-hA2pHC retains B20713 refusal: modified ctx R3 off=96, processed 7859, stack 392; P+0xd41 is cmpq $0,0x60(%r15). post-sx7JR4 retains B17304 refusal: modified ctx R3 off=112, processed 7293, stack 344; P+0xc89 is addq 0x70(%r15),%rcx. The instruction neighborhoods are retained in instruction-evidence.txt. Both remain B-side open.

frontend-neighborhood.txt records why the new distribution does not trigger for post-hA2pHC. Block %18001 merges context+96 from %17990 with unspecified input from %17997 and performs volatile load %18003. Block %17997 ends in a conditional branch to %18001 or %18004. The candidate requires every incoming block to have the load block as its single successor, so this conditional incoming block prevents distribution. Moving its volatile input read before the condition would change which paths observe that input.

Exact next step: in a fresh task worktree, start from candidate.patch and frontend-neighborhood.txt and split the existing %17997 -> %18001 edge before distributing the load. LLVM BasicBlockUtils provides edge-splitting operations. Keep the unspecified-input read on its original taken edge; keep one volatile read on each incoming path. On the context arm, use the existing tag==1 fact to resolve %17988 and reject its tag==4 stack alternative, then emit original ctx with constant displacement in the memory instruction. Check post-sx7JR4's analogous merge next. Generate once, compare to /workspaces/kprog-raw/xctx7/gen/<run>-<post>/trusted_x86.bpf.o, and load changed objects once. The five pending helper requests and prior neighborhoods remain in xctx6/README.md and /workspaces/kprog-raw/xctx7/pending-neighborhoods.txt.

All generation objects, command records, summaries and candidate patch remain on /workspaces. Rebuildable frontend intermediates were removed after the excerpts were saved. No task process or worktree remains. No operational blocker. The current blocker to landing is the unchanged B and zero acceptance gain.
