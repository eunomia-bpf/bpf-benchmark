# Installed negative selftest: investigation open

The same finite full sweep installed the kernel-annotated failure
`verifier_lsm.c/no_null_check` (request 251, native program 1092). The original
LSM mmap_file test requires rejecting an unchecked nullable argument.
The service generated B and returned successful installation. The tester only
TEST_RUNs positive cases; this negative was not executed or attached. No
reproduction or rerun was performed to collect this finding.

The exact native source bytes, generated B/C/proof/link artifacts and logs are
in the byte-equal original request archive, with the full submission row here.
Its generated metadata uses `prog_type: 29`, `section: lsm/trusted`,
`context_kind: raw`, `kernel_kfunc_context: false`. The generated C still models
the original native input's field read. Common raw/typed-context nullability
and lowering need investigation; acceptance alone establishes an annotation
mismatch, not its root cause or the identity of Tetragon's crashing program.

The sweep remains in flight, so summary.json is explicitly partial. Broader
failures include unresolved callback/kfunc targets during proof generation;
first-proof-generation-failure.jsonl preserves the first actual compiler log.
No program exclusion, accepted-outcome rewrite, model weakening or runtime
check was added. The ARM runtime packaging result is separate from safety and
hardware acceptance.
