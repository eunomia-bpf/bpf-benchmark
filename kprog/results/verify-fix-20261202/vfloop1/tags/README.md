# Auxiliary tag local-value optimization

The private packed stack tags are ordinary compiler locals. Their addresses
are used only by the simulator's local tag read/write macros. Ordinary local
optimization preserves their values and can remove dead updates and tag tests.
Pointer representatives retain their existing volatile typed storage.

The stack-cell oracle passes with undefined-behavior checks. Its two scalar-save
expectations now cover the SPILLED_SCALAR behavior introduced by 0364ec053b.
It also covers independent cells within and across words, overlap invalidation,
clears and omitted cells. `cell-tags.txt` retains its output; the earlier two
expectation failures are retained in `cell-tags-prior-expectations.txt`.

Design: `kprog/docs/design.md`, compilation pipeline step 2, specializes the
faithful ISA interpreter to P and compiles B for the stock verifier. This
qualifier change affects private representation only. P and the checker retain
their existing instructions. Per-program stock-checker receipts follow the
source commit under the current commit-first instruction.

The Katran application contains one request. `counts.tsv`, `generation.json`,
`comparison.json` and `verifier-logs.tar` retain its new per-program check,
source identities, objects and stock-checker output. The preceding run is
vfsmall17/rotate and keeps its own source and verdict. The concurrent
vfscalar24 census provides the application/all-program continuation at HEAD;
its per-request source identities identify which B includes this change.
