# Shared tag-word clearing from writable rights

X86CallFrameClear.execute constructs both Mint64 stores from the initial writable rights and retains exact numeric shared-word and null-pointer readbacks, permissions, nextblock and the outside-target memory frame. X86CallFrameClear.selected composes the original guard with the nested volatile clearing loops using CC.Star over CC.Step2. The temps and stable_temps exports use the original nine-command temporaries.

Proof commit: f6aea9a5de66512e6fb46b5ce9ac6968540b8562. Production +0/-0; library proof +53/-187.

The migrated module compiles in 1.08 seconds with peak PSS 1,781,405 KiB. Twenty-two closure queries (21 unique theorems) pass without sorryAx or Lean.ofReduceBool. Existing CC.externalFunctionsSem and CC.inlineAssemblySem remain in the closures. CPUs 16-19, one compiler, existing 8 GiB guard.

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Counts are source inventory at the two named commits. The full dependency scan and retained 1,317-query suite remain pending. Zero stock-verifier loads and timing runs.

Compilation used an isolated worktree artifact overlay. The first attempt stopped at import lookup before elaboration; the second used symlinked unchanged dependency artifacts and compiled the migrated source. Both logs are retained. The worktree was landed and removed. run.py records that build root for provenance; a new worktree is needed to rerun it.

Migrate X86CallFrameComplete.lean: replace byte-tag headerOffset reads with binding+64 shared-word and pointerOffset slot reads, track the numeric shared word and its readback through View/stage_run and the six-stage chain, carry nonvolatile-block hypotheses, and replace InternalRun composition with CC.Star (CC.Step2 ge). Use X86CallFrameClear.execute/selected and the exported temps/stable_temps aliases, which now take word. Then migrate the 41 formal16 drafts and run the full dependency scan and closure suite.

Start from kprog/formal/KProgFormal/ClightRefinement/X86CallFrameComplete.lean and X86CallFrameClear.lean. The removed byte-tag source/header_offset/headerOffset names describe the old layout; use X86CallFrameClearWord.source, pointerOffset and pointer_offset_exact for the shared-word layout.

Downstream drafts and scan drivers: /workspaces/.agent-state/kprog-lanes/coordinator/cx/formal16/pending-shared-tagword.patch, library-readonly.py, topo-guarded-initial.py and direct-cache.json. Pointer-valued unsigned-long ADD remains at its imported boundary. No external blocker.
