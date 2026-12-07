arange164: direct access to aggregate boundary fields

The completed arange163 candidate at 8ffb9e6be3 emitted no B. post-3JT6pR and post-7d0EC6 reached the 6 GiB generation limit, with sampled peak process RSS 6,037,608 and 6,038,656 KiB. post-fSeJSO and post-pzCbRM reached final object emission beyond the configured 4096-byte backend stack bound, with peaks 4,632,248 and 4,637,548 KiB. Entry frames, processed counts and new checker verdicts are unavailable for those four failed generations.

The retained B at 2fe955e751 for post-fSeJSO has a 3344-byte entry frame: first write below 512 bytes B80/R10-513 and deepest access B369/R10-3344. Its recorded refusal remains. Other retained logs are summarized separately by request with vlog.py. All candidate outcomes remain attached to their source commits.

Region 0 retained aggregate copies of 216/512/112 bytes per direction for post-3JT6pR and post-7d0EC6, and 216/512/88 for post-fSeJSO and post-pzCbRM. These are regional copy sizes, separate from final machine-frame size and process RSS. Candidate c605af121e accesses those aggregate fields in their existing typed boundary object; only private scalars receive local cleanup copies. The 4096-case fixture matches original execution across private arrays, anonymous records, backwards boundaries, early returns and nested cleanup; BTF and one stack map remain.

Counts before -> current snapshot: named Tetragon 0/4 -> 0/4; Tetragon cohort 0/17 -> 0/17; Tracee cohort 1/6 -> 1/6; supplied arm64 264/349 -> 264/349. These are the supplied census counts with no new acceptance yet.

Generation uses the candidate worktree, at most three generation processes on CPUs 8-19, with a 6 GiB virtual-memory bound on each generation process only. The new pipeline compares emitted objects with retained B using bsame.py, consults vindex lookup, and loads only claim exit 1; retained or busy objects stop before loading. Each guest has 16 GiB, outside the generation bound. It uses the candidate kprog/verify files at the candidate commit. Spark relay requests will be arange164-1.sh and arange164-2.sh, with the current pod address 10.42.1.20, port 19965.

Raw output: /workspaces/kprog-raw/arange164/typed/. Active jobs and the expected finish are in active-jobs.json. No new load was submitted at this snapshot. The prior collector 1091877 stopped after its completed empty jobs list was recorded; the prior worktree was saved and dropped. The new worktree remains for generation and a landing decision within its three-hour TTL.
