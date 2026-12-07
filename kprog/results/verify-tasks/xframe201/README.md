# post-0s9h2j continuation verdict

Candidate 563cb3f09424c103af693f00323ac8f28bd6cefa (unlanded): Express masked copy continuation with the native unsigned condition.
Its pipeline completed: generation.exit=0, load.exit=0, bsame different, claim exit1 reserved, one indexed checker load, add exit0.
B refused after16777217 processed instructions; first refusal B39098/P0x1585 (fixed native return slots), frame480+0, rounded chain480. Previous b6e8daf711 refused at B38766/P0x155b after16777217, rounded480. Both verdicts remain recorded.
Verification source commit42fcceacadeccb063f960d8a1beeaca6b036c403. No repeated claim or verdict load; no accepted request regenerated or loaded.
Counts on landed source: Tetragon named0/33 ->0/33; Tracee named0/19 ->0/19.

One permitted processing-limit diagnostic started for the new B: pipeline PID1785664, vng PID1785666, /workspaces/kprog-raw/xframe201/diagnostic/run.sh. Started2026-12-07T16:45Z, expected finish approximately16:50Z (guest and capture dependent). Outputs: diagnostic/exit, diagnostic/analyze.exit, diagnostic/full-state.log.gz, loop-heads.json, diagnostic/analyze.log. The analyzer distinguishes true cyclic heads using strongly connected components before ranking captured visits. The diagnostic keeps the existing indexed verdict.

Restored candidates in xframe201 as f06c72fee6 (Consume exact numeric copy positions under proved native masks) and67ed8691da (Express masked copy continuation with the native unsigned condition); fifteen focused tests passed. No new production transformation was made before capture evidence.
xframe200 saved and dropped: /workspaces/kprog-raw/worktrees-saved/kprog-xframe200-20261207T164513Z.
xframe201 saved and dropped: /workspaces/kprog-raw/worktrees-saved/kprog-xframe201-20261207T164639Z.
Original candidates9ec115ce3b and563cb3f094 remain in the object store; restore these or f06c72fee6/67ed8691da in the next task worktree, resolving freeze-open.tsv by retaining all rows.

Exact next step: after pipeline1785664 exits, read diagnostic/analyze.exit and loop-heads.json once. Do not repeat this capture or claim/load of563cb3f094. Use the heaviest true cyclic head and its differing value state to make the next semantic identity in lowering, keeping native flags and memory operations, rounded call chain<=512. Generate post-0s9h2j only with that task worktree gen.py under6GB, compare to /workspaces/kprog-raw/xframe200/gen/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j/trusted_x86.bpf.o using bsame.py's printed word, then claim and load changed reserved B once outside the6GB limit. Land only on the named gain; otherwise record the first refusal and P mapping. Preserve /var/tmp/kprog-tmp/xframe198/mapping for source reconstruction.
Blocker: only the running permitted diagnostic remains; no session waits for it.
