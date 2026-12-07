atetframe268: finite helper stack-release specialization, generation running.

Production candidate b6a711aa02aaacb365fa50eca742294a8c417bfa — Specialize arm64 helper release to native frame prefixes (task worktree, not landed).
Native layout analysis of post-JJoagQ proves SP in {-224,-208} at P0x1900, P0x190c and P0x1918. The 288-byte arena therefore releases an ordered 64- or 80-byte prefix. The change shares the first 64 independent reads, conditionally emits the next 16, and preserves byte domains and tag clearing. Unknown source aliases retain the general implementation. The saved 03a45308ce dependencies are included.
Design basis: kprog/docs/design.md specialization step 2, specializing the faithful interpreter to P before standard checking.
Eight focused tests passed. Generated C confirms the 64/80-byte expansion at both named helper instructions. Generation runs with its own 6 GiB limit; guest loads use 16 GiB outside it.

Named counts before -> current: Tetragon 0/1 -> pending; BCC, Cilium, Katran, OTel, Tracee each 0/0 -> 0/0.
Retained predecessor B at 03a45308ce remains refused after 16,777,217 processed, frame 384 B, first refusal B18562/P0x1900. No new verdict is reported here.

Running jobs: generation launcher PID 1159201; detached pipeline driver PID 1161469. Expected generation output: /workspaces/kprog-raw/atetframe268/gen/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ/; status generate.rc. Expected Spark output: /workspaces/kprog-raw/atetframe268/results/atetframe268-001/ and load-results.json. Expected finish: generation and one-load collection within roughly 25 minutes of launch, by 2026-12-07T05:31Z; pipeline records any timeout in pipeline.error.
The pipeline compares against atetframe264 B with bsame, creates the request context, observes the shared claim result, loads only a reserved changed B once, indexes the verdict, and lands on acceptance or saves/drops otherwise. finalize.py updates this receipt and both result.md files with the collected result and commits that receipt. Pod address read for this task: 10.42.1.20; transfer port 52881.
Exact next step: read pipeline-state.json, pipeline.error if present, and receipt-commit.log. If the pipeline completes, use the new indexed verdict and instruction evidence for the next task. If it stops, continue only its outstanding generation/comparison/claimed load, preserving all recorded verdicts. No external blocker is known.
