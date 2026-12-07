aframe312: candidate c13c0c6ac03b502944aa0bea4b7a6a00afa82431; generation and detached follow-through running.

Previous candidate 44205744ae refused at B21960 / P+0xcb0 after 5057 processed instructions; frames 472/16 B, rounded chain 512 B. Its existing result was read once, with zero regeneration and zero reload. The refusing instruction adds the 288-byte arena bias to a map pointer inside helper-argument stack-coordinate dispatch.

The candidate preserves 047d21e4fb non-coordinate stores, selects the residual region by the three-level native source origin P+0x5364 / P+0x3588 / P+0x18a8 and expanded operation column, and uses native layout must facts for non-stack arguments of map lookup. Unknown and stack arguments retain existing dispatch. P, helper effects and BTF requirements are preserved. Four source-fact cases, production-origin matching across block renaming and distinct or truncated origins, optimizer build and Python syntax passed. The helper metadata fixture was not run because its closed.ll prerequisite is absent; generated LLVM/BTF agreement is checked by the follow-through.

Only post-HZ4h1r is generated. The follow-through records frame measurements and bsame comparison, loads only a changed B with rounded chain at most 512 B and claim status reserved, and records each actual first load with vindex add. It lands on acceptance or saves and drops otherwise. No new verdict yet.

Counts before -> after: BCC 23/23 -> 23/23; Cilium 28/28 -> 28/28; Katran 1/1 -> 1/1; OTel 6/13 -> 6/13; Tetragon 66/115 -> 66/115; Tracee 140/169 -> 140/169; arm64 264/349 -> 264/349; post-HZ4h1r 0/1 -> 0/1.

Generation PID 1594059; follow-through PID 1594713. Expected completion about 14:10Z. Output: /workspaces/kprog-raw/aframe312/completion.json, generated-checks.json, comparison.txt, indexed-verdict.json, vlog.txt and refusal-mapping.json. Worktree /var/tmp/kprog-worktrees/kprog-aframe312 has the normal three-hour TTL; follow-through performs cleanup.

Exact next step: Read /workspaces/kprog-raw/aframe312/completion.json once it exists. If absent, inspect generation.rc, pipeline.done, followthrough-driver.log and active PIDs, and finish only the missing comparison, claim, first load, collection or cleanup step; never reload an indexed B.
