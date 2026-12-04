# Next step

Continue auxiliary frame reduction for post-TNNfTY from the landed compiler source. Start with programs.tsv, handoff.json, latest-refusals/*.txt and kprog/verifier_shaping.py:reuse_frame_storage, then arm64_abi.py:collect_layout and verifier_range_shaping.h. The frame refusals remain compiler-side storage questions; a P-side cause has not been established.

The range/pointer and instruction-limit handoffs are complete by request id in handoff.json. The coordinator census should regenerate the rest of the cohort from landed master, preserving matching retained verdicts. Raw generation, objects, comparisons, contexts and load archives remain at /workspaces/kprog-raw/aframe22/aframe26/. The candidate generation and first-verdict work is complete. The next census starts at landed master, including the concurrent copy-helper change. Final process and landing status is in completion.json.
