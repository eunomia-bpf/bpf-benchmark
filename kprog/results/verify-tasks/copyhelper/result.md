Latest continuation: [round4/result.md](round4/result.md).

# Result and continuation

The zero-fill step is complete and landed: production `621e8be26b80ff989aacfcbd31f0cbf22eea3791`, validation scope `1226d898419a38419198ef517033feaf87844136`. The task worktree was removed. The 33 target verdicts and the accepted control are recorded. x86 Tracee gains `post-ByqAD8`; the accepted control remains accepted.

Next: integrate these records into the current-master census. Begin with `programs.tsv`, `generation.jsonl`, the phase identity JSON files and `landing.json`. Compare newly generated master B with the most recent retained object using bsame and query the shared verdict index before any first load. The recorded source commit precedes other independently landed changes, which master preserves.

For xhelparg continuation, start from `instruction-reasons.tsv` and archive windows for `post-nlZ2UW`, `post-rBe7PB`, `post-rgPk8n` and `post-2m5FnS`. The arm64 success test narrows one masked register while the eventual map write uses a separate 16-bit offset; the x86 source read reaches the end of its private stack map. Current master contains subsequent range and string-fact work, so compare against it first.

For alimit continuation, start from the 21 analysis-limit rows in `instruction-reasons.tsv`, their `windows/*-after.txt` and source mappings in `after-source.json`. Preserve the original first-zero exits and per-byte recovered faults shown in `copy-counterexamples.json`; native copy and fill cases with those behaviors require a faithful representation. For entry-frame continuation, start from the seven auxiliary-frame rows and the recorded entry offsets.

Files: `kprog/verifier_shaping.py` (x86_bounded_fill_calls, Arm64CallReturnShaping and range/loop passes), `kprog/arm64/arm64_sim_local_bpf.h` (native libc bytes and tag effects), `kprog/verify/gen.py`; raw generated B and contexts in `/workspaces/kprog-raw/copyhelper/`.

Runtime state: all generation and load jobs have finished; no background generation or load remains. No external execution blocker remains. The stock refusal reasons are retained per request. The Spark transfer HTTP server and compiler intermediates are cleaned up after receipt construction; run data and generated B stay on the PVC.
