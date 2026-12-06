aframe139: arm64 copy-tail generation memory

Request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY (Tracee).
Tracee named cohort: before 0 accepted / 1 refused; after 0 accepted / 1 refused.
Other applications: zero generations and loads; application totals remain with the coordinator census.

Candidate commits:
deb49e5e54 — Restore saved copy-tail continuation and packed-tag definitions.
eb40d686b9 — Share exact arm64 copy-tail native prefixes before promotion (saved and dropped).
Generation and verification-code source: eb40d686b9.

The three aframe138 compiler experiments all stopped at the 6 GB address-space limit: baseline 6185112 KiB peak RSS / 268.15 s; scalar-first 6185276 KiB / 242.97 s; early-CSE 6186000 KiB / 227.67 s. Baseline and early-CSE stopped in SROA; scalar-first stopped in PromotePass. None produced optimized bitcode, so output equality is unavailable.
Baseline evidence: 589013 allocas, 592105 basic blocks; SROA received 6168587 instructions, or 5315548 after early CSE.
The candidate factors repeated native tail prefixes. All 264 base/mask paths have equal emitted operation traces; emitted known-operation calls decrease from 1320 to 759. The 231 remaining embedded load/store pairs have matching constant offsets and adjacent continuations.
Focused check: python3 check_tail.py REPOSITORY /workspaces/kprog-raw/aframe139/tail-before.c.

Unoptimized bitcode decreases from 167850396 to 137599776 bytes. This is a compiler input size; completion under 6 GB remains pending.
Retained c3553ab386 B remains refused at B24753 / P0x3314: 16777217 processed instructions, 440-byte frame.
New generation: generated, 313.4 seconds.
Generation diagnostic: 
New B verdict: refused.
Checker summary: /workspaces/kprog-raw/aframe139/result/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY.log.gz	refused	B23925	BPF program is too large. Processed 16777217 insn	processed=16777217	stack=440
Bytecode comparison: different: rel .relkprobe/trusted sec kprobe/trusted
Index claim: reserved.

Exact next step: Read the new verdict and candidate disposition. Continue only the requests still refused; for generation failure, inspect the recorded compiler diagnostic and reduce the remaining promotion workload.
Raw output, scripts and process receipts: /workspaces/kprog-raw/aframe139/.
Expected background completion: approximately 2026-12-06T04:10Z; generation can take longer.
generation PID: 441068.
continuation PID: 443287.
load-server PID: 446597.
ir-census PID: 443766.
