# Scalar-address instruction correspondence

Native-inspection checkpoint: 67d5362309.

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

## Division-range completion

Production commit: 525ca3f7227200b6ab0dd13f357bf40cc2ef4335. Production change: 44 added lines and 1 replaced line in two x86 B-generator files.

The native high-word predicate (a | b) < 2^32 implies each operand is below 2^32. The generated B now retains those two operand bounds through equivalent unsigned comparisons and preserves the divisor's ALU32 truncation. The native predicate, quotient, remainder and divide-fault behavior are preserved. Design: kprog/docs/design.md, core idea: a faithful target-ISA interpreter is a pure translator that inserts no checks, and the stock verifier applies its ordinary safety analysis.

## Selected program results

Generation base: dad080996b7148a44528342d3641919077621766 plus the recorded two-file production diff. Generation/launcher tool-tree commit: 6c4b5270bcc0500b65222f9658f6ea9179fac8a0. The guest loads used the shared tool tree at 7af777daa2130dff6b77289e410a0e3e1cdbb473; verify_guest.py was last changed by 8991e944c9c63730bac0b60e84d43ad8ffc7a415 and its SHA-256 is 8c78220f6301f928e987fa7fde24854c12131b6a581461e3222a03eb0d65cd56. All three candidate generations recorded identical start/end source identities. Their P proof object bytes equal the prechange objects.

| Application | Request | Before | After | After processed instructions |
|---|---|---|---|---:|
| Tetragon | post-pealie | refused | accepted | 5661 |
| BCC | post-ISfYZl | accepted | accepted | 1527 |
| Katran | post-nviD7W | accepted | accepted | 1433710 |

The retained first refusal for post-pealie is R0 invalid mem access scalar at B instruction 277 (5313 processed instructions). The selected problem gains one accepted program and retains both accepted controls. range-equivalence.json records 1,066,580 predicate identity checks. artifact-identities.tsv records P/B hashes, and verification-records.tar.gz contains generation identities and per-program stock-verifier results.

## Named group classification and coverage

The historical scalar-address group contains 162 requests. native-classification.tsv classifies 158 as P-side, two as accepted before the division change, post-pealie as B-side with candidate acceptance, and post-pE4Jx8 as a remaining B-side context load. The retained P instruction offsets and object hashes are recorded per request; native-evidence.json.gz preserves their supporting native/context/helper evidence.

| Application | Named requests | Prechange loaded | Prechange accepted | Candidate loaded | Candidate accepted | P-side classification |
|---|---:|---:|---:|---:|---:|---:|
| OTel | 6 | 6 | 0 | 0 | 0 | 6 |
| Tracee | 72 | 51 | 0 | 0 | 0 | 72 |
| Tetragon | 48 | 1 | 0 | 1 | 1 | 47 |
| BCC | 4 | 2 | 1 | 1 | 1 | 2 |
| Cilium | 31 | 0 | 0 | 0 | 0 | 31 |
| Katran | 1 | 1 | 1 | 1 | 1 | 0 |

These columns count retained loads in this task, by application within the named group. The coordinator census supplies full application and all-program counts. named-verdicts.tsv records each request, including not-loaded entries.

## Remaining causes

- post-pE4Jx8: an indexed typed context load becomes a probe-read and loses the stock BTF pointer type. Its P dereference is at 0xe8; the retained B refusal is at 185. This belongs to xctxchain.
- post-fBBMk9: the first retained refusal includes a separate stack-pointer representation loss. Its retained P also directly dereferences an integer helper result stored in ordinary map data at 0x2c8; both causes remain recorded.
- post-Odott1: P loads an unconstrained map byte at 0xa81 and divides by it at 0xa95. Its current refusal corresponds to the native divide-fault arm at B instruction 16498.

Raw records and the predecessor's broader application-generation batch remain under /workspaces/kprog-raw/xscalar/. The scoped landing uses the three selected programs above; the broader batch is separate from the coordinator census.

Landing: production 525ca3f722 and receipt 379b5da84c reached master through wt.sh land. The shared packet-bounds compiler was rebuilt. The task worktree and its libbpf bind mount were removed.
