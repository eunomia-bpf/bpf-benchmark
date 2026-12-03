# Scalar-address instruction correspondence

Inspection source: `dad080996b`. The named set contains 162 requests from
`verify-baseline-20261202`: OTel 6, Tracee 72, Tetragon 48, BCC 4, Cilium 31,
and Katran 1. `native-classification.tsv` identifies each request by its input
and linked-P SHA-256. All 162 input and retained-P hashes were checked against
the files used for the instruction evidence.

The native inspection identifies P-side limitations in 157 requests:
OTel 5, Tracee 72, Tetragon 47, BCC 2, and Cilium 31. The evidence includes
integer-helper results and numeric values from ordinary maps or raw contexts
that P directly dereferences. The helper prototype and target BTF are retained
in `native-evidence.json.gz`. The target BTF has no VAR entry for the symbol
used by the 31 Cilium requests. Native P and the stock checker are unchanged.

Three requests retain B-side first-refusal candidates. `post-Odott1` and
`post-pealie` lose separate operand ranges at an OR high-word comparison
before 32-bit division lowering. `post-pE4Jx8` reads a pointer-typed tracing
context slot through probe-read in B. Its target BTF parameter types are
pointers. `post-fBBMk9` also has a retained B-side stack-pointer representation
failure; its separate P-side direct read is recorded at native PC `0x2c8`.
The remaining two requests, `post-ISfYZl` and `post-nviD7W`, await the new
per-program load results.

This checkpoint records native instruction classification. The new B
generation and per-program stock-verifier loads are in progress under
`/workspaces/kprog-raw/xscalar/current-gen` and `current-verdicts`.
It adds zero production lines and performs no additional verifier load.
