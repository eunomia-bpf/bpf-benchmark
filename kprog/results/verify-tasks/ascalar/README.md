# arm64 scalar stack range preservation

Production commit: `e1bc8f9c2dc5c2f1698c6ac339b2f3152cd03cad`.
Stock-verifier load tool commit: `90eb95b995f2dd20e4f33995d7b83b62bc32ca9f`.
Raw records: `/workspaces/kprog-raw/ascalar/`.

Full scalar stores retain an equivalent local representative across architectural
stack reloads. Partial stores, released cells, helper outputs and opaque aliases
invalidate those representatives. The generated register tag remains scalar.
The reachable helper models determine whether external stores can alias the
private stack. This follows design.md:71, the faithful interpreter that inserts
no checks.

The task worktree generated candidate4 and candidate5 from base
`e9d0bfd40b5b840144b41f04541f06d8fba139a6` with the identical patch SHA-256
`eb8a9d03171ec0d87ada466dad002b0e00cfa29eeb3c3007087b00db4b361fdb`.
Candidate5 completed the 16 application requests whose frontend compilation had
not completed in candidate4. Its cached frontend inputs and compiler outputs
were matched by source, proof, preprocessed-token and bitcode hashes.
Each newly generated B was loaded once in the existing task KVM guest on Spark1.
`programs.tsv` records each request, baseline and new verdict, diagnostic, input,
artifact and log hashes. `identity.json` records the kernel and compiler identities.

| Scope | Application | Before accepted | After accepted | Total |
| --- | --- | ---: | ---: | ---: |
| Named requests | Tetragon | 0 | 0 | 16 |
| Named requests | OTel | 0 | 1 | 2 |
| Applications | Tetragon | 49 | 49 | 114 |
| Applications | OTel | 4 | 5 | 6 |

All 53 previously accepted application requests remained accepted. The gained
request is `post-4PVpCs`. These counts describe the retained task candidate;
the coordinator census records the combined master state after landing.

The scalar-cell check passed against both the task header and the landed header:
full stores, partial writes, private copies, helper outputs, invalidation and
alias writes. Python syntax compilation and diff whitespace checks passed.
The production diff is 86 added and 19 removed lines across two files; there
are no added production test files.

The 16 named Tetragon refusals retain the original 0..2047 range in B. Their next
refusal is the copy offset: B masks with 4088, adds 8 and ORs 4; the checker
tracks the resulting maximum as 8188 for a 4104-byte map. For `post-3zovZd`,
the failing store is B7526. `post-Dm04J3` and `post-vA39Fl` fail at B5247;
the other 14 fail at B7526. Each diagnostic is in `programs.tsv` and its raw log.

`post-BxGDlf` remains refused at B2963: the destination offset is tracked as
`0..0x3fffffffc0` before the helper call. Follow-up work is to preserve the
native copy/index relations for these 17 requests, then record the coordinator's
all-program census. The current evidence establishes these compiler/checker
range symptoms; their P-side classification remains open.
