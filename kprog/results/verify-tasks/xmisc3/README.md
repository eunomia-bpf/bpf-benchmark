# Cilium two-offset read candidate

Generation source: `78330f95e9e3fa11bbcc52e6a97e450a63e04362` with the 74-line candidate in `candidate.patch`. Verification utility: `c6db3ef927932077af2c9cbe7b9507c483d222f9`. Raw outputs: `/workspaces/kprog-raw/xmisc3/`.

The candidate added a shared ranges/provenance IR rule in `kprog/x86/packet_bounds_ir.cpp`: recognize an address formed from public packet data and a scalar with one unknown bit, then express the existing selection as one fixed-offset read on each branch. Both newly generated B objects compare `same` with their retained objects using bsame.py. The candidate did not change either target B. Cilium pair accepted: 0/2 -> 0/2. Production commits: 0. The worktree was dropped and its patch saved at `/workspaces/kprog-raw/worktrees-saved/kprog-xmisc3-20261203T124735Z`.

`post-3K6LOf` and `post-lPt6tY` retain the refusal at B2183, `R2 offset is outside of the packet`, processed 7308, stack 408. P instruction 0x632c (proof P 0xca0) is `movl 0x1a(%r12,%rax,4), %eax`. The existing 34-byte packet bound and boolean 26/30-byte choice are documented with register and instruction excerpts in `../xmisc2/refusal-excerpts.md` and its per-request P/B files.

Four host-only IR cases passed: boolean and nonzero-low finite choices split; two-unknown-bit choices and packet-end fields retained. Every test output compiled with llc-18. `offline-checks.json` records the outcomes. Real B objects remained unchanged; the actual frontend representation still needs inspection.

The script erroneously launched the guest after both comparisons returned `same`. Both unchanged B objects were loaded again and refused. These are two repeated loads, zero newly loaded unique B objects. `records.jsonl` and the committed gzip logs preserve those attempts. Future load request files must be built from `different` comparison results before starting a guest.

Application counts in `counts.tsv` are the inherited xmisc2 overlay of the 1140Z census: BCC 24/25, Cilium 57/64, Katran 1/1, OTel 12/14, Tetragon 50/116, Tracee 39/167; total 183/387 before and after. This task ran the Cilium pair only; it did not run a new census.

Next step: capture the optimized frontend IR for `post-3K6LOf` before gen.py removes intermediates, locate the load corresponding to proof-P 0xca0, and inspect its address/base and boolean producer. Adapt `split_finite_packet_reads` to that actual representation while preserving widths, wrapping and frozen values. Generate the pair, compare first, and load only changed B. Begin with `candidate.patch`, `check_finite_reads.py`, `requests.tsv`, `equivalence.tsv`, and the xmisc2 instruction excerpts. No external blocker. The jump-sequence pair and post-xphN8u analysis limit remain open.
