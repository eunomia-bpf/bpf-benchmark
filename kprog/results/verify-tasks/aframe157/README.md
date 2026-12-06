aframe157: split arm64 copy-tail metadata into four-slot groups

Request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY (Tracee).
Candidate ff404ae5c708ab97f39475348bc60715dbd24fb4: metadata slots 16..19 and 20..23 occupy independent words with four complete four-bit tags each. Native memory operations and tag values are preserved. Metadata allocation increases by eight bytes when slot 20 exists. The restored saved chain is included in the candidate.

Host tag checks passed for 13 capacities (1..64 slots), all 16 tag values, sibling preservation, and split boundaries. The 50-slot case passed 51,200 updates and 2,560,000 reads.

Candidate verdict: refused. /workspaces/kprog-raw/aframe157/result/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY.log.gz	refused	B11783	BPF program is too large. Processed 16777217 insn	processed=16777217	stack=480
The executable comparison and indexed claim are retained in bsame.txt and claim.json. A changed B reserved by this call received one ordinary guest load. A retained or busy claim receives zero new loads. Generation used the task worktree under a 6 GiB process limit; guest validation used no such limit. Verification source: ff404ae5c708ab97f39475348bc60715dbd24fb4.

Tracee named cohort before: 0 accepted / 1 refused; after: 0 accepted / 1 refused. Other applications: zero generations and zero loads. Full application totals remain with the coordinator census. Prior indexed verdicts remain attached to their B and generating commits.

Worktree action: drop. The candidate was saved and dropped; no production change landed. Raw logs, object, context, scripts and archives remain at /workspaces/kprog-raw/aframe157/. The generation and load jobs have finished. No task worktree remains.

Exact next step: Inspect the new refusal instruction in instruction-evidence.json, compare its metadata selectors with the preceding capture, and measure the remaining state distinctions before choosing a further representation change.
