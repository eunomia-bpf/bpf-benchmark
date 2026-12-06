aframe159: destination-local arm64 packed-tag updates, generation in progress

Recorded 2026-12-06T06:46:58.750343+00:00.
Request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY (Tracee).
Candidate c43726119d9fb89c8028b0843fd720688cfffe3f restores the saved ff404ae5c7 chain and replaces the all-word masked tag update with a destination-local update. Dynamic destinations select one fixed-offset metadata word before reading or writing it. Every four-bit tag and sibling nibble is preserved; native byte operations and supported destinations keep their semantics. The freeze-open entries cite aframe158 B11783 / P0x3318 and unrelated words 2 and 5 before the source changes.

Host checks passed: all 16 tags at every slot in 15 capacities (8..1024 bytes), 28,416 updates and 1,740,672 sibling reads. They also check untouched metadata words and layout boundaries. check_tags.py extracts production macros, expressing only the BPF-specific zero-mask assembly as equivalent host C.

Tracee named cohort before: 0 accepted / 1 refused; current retained count: 0 accepted / 1 refused. The candidate has no verdict yet. Other applications: zero generations and zero loads. Application totals remain with the coordinator census. Prior verdicts stay with their own B and source commits.

Generation PID 634370, raw generation.log and generation.rc under /workspaces/kprog-raw/aframe159. Generation alone is limited to 6 GiB; it uses CPUs 8..19 and the task worktree /var/tmp/kprog-worktrees/kprog-aframe159. Continuation PID 635771 runs continue.py; continue.log records failures. Expected generation and load completion is approximately 5..15 minutes after launch, depending on compilation and guest execution. The task worktree must be landed or saved and dropped within its three-hour lifetime.

The continuation compares against retained aframe157 B with bsame.py, records lookup and claim, and queues exactly one changed reserved B through relay request spark-relay/req/aframe159-1.sh. Retained and busy claims skip loading. Its Spark1 driver uses a 16 GiB guest outside the generation limit, writes /home/yunwei37/kprog-verify/aframe159-load/driver.pid and guest.pid, and uploads aframe159-batch-159-result.tar.gz through port 19959. postprocess.py indexes the verdict and runs finalize.py. The finalizer maps a refusal to its P instruction, lands an acceptance or saves and drops a refusal, commits the completed receipt, and updates both result.md copies.

Exact next step: read generation.rc, continue.log, load-next.log and any relay response aframe159-1.out/.rc; allow the running pipeline to finish without another generation or claim. After an upload, read load-summary.json, index-add.json, instruction-evidence.json, source-map.json and finalize.done. If the pipeline fails, continue only its unfinished step: claim exit 1 already reserved permits its first load; exit 0 retained and exit 3 busy permit none. A completed refusal needs one diagnostic of that new B to measure remaining state distinctions before another representation change. An acceptance needs the coordinator census after landing, with zero reconfirmation loads.

No infrastructure blocker is recorded. No production change has landed yet; the candidate commit remains in the task worktree while generation runs.
