aframe159: destination-local arm64 packed-tag updates

Request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY (Tracee).
Candidate c43726119d9fb89c8028b0843fd720688cfffe3f: dynamic packed-tag writes select a fixed-offset metadata word before reading or writing it. Unrelated metadata words are untouched; all four-bit tags, sibling nibbles and native byte operations are preserved. The restored ff404ae5c7 chain is included in the candidate.

Host tag checks passed for 15 capacities (8..1024 bytes), all 16 tag values, sibling preservation, untouched metadata words and layout boundaries: 28,416 updates and 1,740,672 sibling reads. Tests extract the production macros; only the BPF-specific zero-mask assembly is expressed as equivalent C for the host.

Candidate verdict: accepted. /workspaces/kprog-raw/aframe159/result/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY.log.gz	accepted	B-		processed=15004437	stack=448
The executable comparison and indexed claim are retained in bsame.txt and claim.json. A changed B reserved by this call received one ordinary guest load. A retained or busy claim receives zero new loads. Generation used the task worktree under a 6 GiB process limit; guest validation used no such limit. Verification source: c43726119d9fb89c8028b0843fd720688cfffe3f.

Tracee named cohort before: 0 accepted / 1 refused; after: 1 accepted / 0 refused. Other applications: zero generations and zero loads. Full application totals remain with the coordinator census. Prior indexed verdicts remain attached to their B and generating commits.

Worktree action: land. The candidate landed. Raw logs, object, context, scripts and archives remain at /workspaces/kprog-raw/aframe159/. The generation and load jobs have finished. No task worktree remains.

Exact next step: Refresh the coordinator census with this landed acceptance; retain this B verdict without another generation or load.
