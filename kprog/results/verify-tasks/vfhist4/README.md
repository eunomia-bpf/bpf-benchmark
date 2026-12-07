# post-x5cCW4 frame-storage continuation

vfhist4 session: frame objects measured; candidate generation running.
Production candidate: 022f0a75bc192d8a2bd17e7c59f038e627b00b14 — Shorten private x86 pointer-cell lifetimes for oversized frames (24 additions, 7 deletions, 4 files). Not landed.
Named historical application counts before -> after: Tracee 75/95 -> 75/95; Tetragon 18/38 -> 18/38; OTel 6/6 -> 6/6; total 99/139 -> 99/139. This session targets only post-x5cCW4 (0/1 -> 0/1).
Current master c0fe8d3f13 generated B identical by bsame.py to vfhist3's retained B; reused refusal, zero checker loads and zero new claims.
Existing layouts measured main/helper frames 584/16, 576/16, 576/16 B. Final main-frame objects outside 512 B: source MIR 554,555,556,557,558,560,561,562 at -520,-528,-536,-544,-552,-560,-568,-576.
Baseline rejection remains B2/fp-520 in the generated entry prologue, before P. Existing zero-folding, spill rematerialization and liveness-based slot reuse found zero reductions on the first-layout MIR.
Candidate fallback retains all existing fitting layouts and lets LLVM optimize private pointer cells only after all three existing layouts exceed the frame bound. Native bytes, pointer values and provenance tags retain their operations.
Validation completed: Python compilation; host executable storage checks for default and fallback layouts, eight branch selections each, both exit 0. Candidate B still needs its generated frame measurement and verdict.
Running PID 841178: generation on CPUs 8-19, generation-only 6 GB limit; expected completion about 2026-12-07T01:25:30Z. Log /workspaces/kprog-raw/vfhist4/generate-candidate.log; output /workspaces/kprog-raw/vfhist4/gen/x86_kvm_corpus_20261201_143829_608812-post-x5cCW4/.
Worktree /var/tmp/kprog-worktrees/kprog-vfhist4, created about 01:11Z; retain for the running generation and continuation; land or save/drop before 04:11Z.
Exact next step: inspect candidate gen.json; run python3 /workspaces/kprog-raw/vfhist4/frame_evidence.py candidate; then start setsid nohup python3 /workspaces/kprog-raw/vfhist4/check_ready.py > /workspaces/kprog-raw/vfhist4/check-candidate.log 2>&1 < /dev/null & outside any generation memory limit. The prepared driver compares with bsame.py, stops on same/retained/busy, claims once, loads only reserved B with run_guest.sh, adds its indexed verdict and summarizes with vlog.py.
If accepted, land 022f0a75bc with wt.sh land vfhist4 and update the receipt with landed hash and counts. If refused, map the first instruction using /workspaces/kprog-raw/vfhist3/btf_mapping.py and its generated-source native label; preserve the verdict and candidate, then save/drop the worktree. If main frame still exceeds 512 B, record remaining frame objects before the next change.
Session ends because only the background generation remains. No timing, paper or checker changes. Blocker: candidate measurement and verdict pending. No pending index claims.
