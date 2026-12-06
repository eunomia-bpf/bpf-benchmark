aframe157: four-slot copy-tail metadata candidate; first validation in progress

Request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY (Tracee).
Candidate ff404ae5c708ab97f39475348bc60715dbd24fb4 separates slots 16..19 from 20..23 into independent four-slot metadata words while preserving complete tags and native memory operations. It restores the saved lowering chain. Metadata allocation grows by eight bytes. Host checks passed for 13 capacities and all 16 tag values with sibling preservation; the 50-slot case passed 51,200 updates and 2,560,000 reads.

Generation completed in 160.0 seconds under the 6 GiB generation-only process limit. bsame.py reports different executable relocations and code relative to retained aframe154 B. vindex claim exit 1 reserved this changed B for its first load. Generated stack offsets reach 480 bytes; the prior indexed B had a recorded 456-byte frame. No repeat load has been requested.

Tracee named cohort before: 0 accepted / 1 refused; after: 0 accepted / 1 refused retained, with candidate verdict pending. Other applications: zero generations and zero loads. Full application totals remain with the coordinator census. Candidate has not landed.

Active transfer/recording server PID: 612161. Generation PID 607991 has finished. Relay request: spark-relay/req/aframe157-1.sh (or its completed copy in done/); response: spark-relay/res/aframe157-1.out and .rc. Spark driver and guest PIDs will be written under /home/yunwei37/kprog-verify/aframe157-load/driver.pid and guest.pid. Expected completion: within about five minutes of relay execution. The 16 GiB guest load has no generation-process address-space limit.

Automatic continuation: load-server.py receives aframe157-batch-157-result.tar.gz, starts postprocess.py to record the indexed verdict, then finalize.py maps the refusal instruction, lands on acceptance or saves and drops the task worktree otherwise, rewrites this receipt/result.md and commits the final receipt with csub/commit.sh. Logs: postprocess.log, finalize.log, receipt-commit.log; completion: finalize.done. All are under /workspaces/kprog-raw/aframe157/. Transfer server exits after finalization. Worktree: /var/tmp/kprog-worktrees/kprog-aframe157, created this session, TTL at most three hours.

Exact next step: read /workspaces/kprog-raw/aframe157/finalize.done and the final result.md when the load completes. If absent, inspect Spark driver.log and the relay response, then resume the prepared postprocess/finalize scripts without loading this B again. Preserve its claim until its first verdict is recorded. No semantic acceptance claim has been made for the candidate.
