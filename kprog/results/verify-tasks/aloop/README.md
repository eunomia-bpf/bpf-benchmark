# Arm64 Tracee counted-copy investigation

The single-function counted-loop step is complete. The two named targets
remain refused by the stock checker at its exploration limit. The retained
P-side classification in ../atrlimit22/README.md continues to apply to this
tested representation. The candidate was saved and the aloop worktree dropped;
production changes landed: zero.

| Application | Request | Before accepted | After accepted |
|---|---|---:|---:|
| Tracee | post-BYpc61 | 0/1 | 0/1 |
| Tracee | post-JKA8lH | 0/1 | 0/1 |
| Tracee | post-1Pr8DN, retained accepted control | 1/1 | 1/1 |
| Tracee | named scope | 1/3 | 1/3 |

These are the three named requests, not an application-wide census. Other
applications were not examined. No timing run was performed.

## Final candidate and loads

The inherited candidate represents the native copy with an inlined counted
loop, remaining = limit - index, preserving the W-derived bound, byte-dependent
exit, each source-read/fault choice and destination write. Native AND, nonzero
branch and subtraction establish bound 0..4094 at the selected copy sites.
The candidate exposes that range in B. Native P, loader and checker were
unchanged. The retained equivalence fixture reports 1,152 cases covering
bounds, zero-byte exits, faults, source-address wrap and destination contents.

counted-and-comparison.json records different B for post-BYpc61 and
post-JKA8lH relative to counted-range. Each changed B was loaded exactly once.
counted-and-control-bsame.txt records the same executable B for post-1Pr8DN;
its accepted after-verdicts result was retained without a new load.
The intermediate counted-range candidate was the same B as counted and
received no loads.

| Request | Final verdict | Refusing B index | Processed instructions | Stack |
|---|---|---:|---:|---:|
| post-BYpc61 | refused: BPF program is too large | 151456 | 16,777,217 | 448 |
| post-JKA8lH | refused: BPF program is too large | 151456 | 16,777,217 | 448 |
| post-1Pr8DN | retained accepted | none | 7,277,856 | 384 |

The final target loads used one 8 GiB, two-vCPU KVM guest on spark-9773,
two load workers, kernel 7.0.0-rc2+. Both completed with loader rc=2 and
guest driver exit=0. The guest powered down. The earlier counted candidate
recorded post-BYpc61 at the 65,537-jump limit after 12,690,099 instructions
and post-JKA8lH as load-error rc=-9; those distinct records are preserved in
history-summary.tsv. The final candidate gave both targets checker verdicts.

## P instruction and register evidence

For each target, B151431..151433 performs the byte store corresponding to
P0x4c14, strb wzr, [x8, x15]. B151434..151456 is the following simulator
tag-state handling for that native store; analysis ends at its stack read
of fp-232. BTF source entry B151431 names generated source line 16134.
The per-request native-map excerpts retain the P0x4c14 comment at line 16133.

P0x4b44 computes length-1; P0x4b48..0x4b64 compares the index with that
bound, reads and stores a byte, increments the index and repeats only while
the byte is nonzero. P0x4b4c takes the bound exit to P0x4c14.
The later native copy P0x5014..0x5034 and its exits are also retained in
the per-request native-copy excerpts.

Immediately before the final refusal, the checker knows R6 is 0..4094,
R7=R8=2273, the byte is 1..255 and the destination map extent is 32768.
The store address range is 0..20477 within that map. fp-240 remains the
concrete tag word 0x606000600000000. Thus this tail does carry a native
bound and a concrete tag; the reported refusal is the global analysis
instruction limit. Each log reports total_states=308766 and peak_states=10315.
The retained excerpts describe this tail, not every explored path.

This preserves the earlier P-side exploration-limit result for the frozen
data-dependent native copies under the tested representation. It does not
assert that P is unsafe, that its copy is unbounded, or that every possible
faithful compiler representation has been exhausted.

## Provenance and disposition

Generation base: 5033d260a389e7a71b48a3e326b2e8ac76f210f0 plus the saved
counted-and-final-candidate.patch and counted-and-source-sha256.tsv.
Verification driver commit: c6db3ef927932077af2c9cbe7b9507c483d222f9.
The per-guest kernel, verify-b and verify_guest hashes are in
verdicts/counted-and-identity.json. The original request objects have SHA-256
d38c25de9007bae473811108e4ee6426164fa4bf251d34d1b01827925850ff0f.
Original B, generation records, logs and archives remain in
/workspaces/kprog-raw/aloop/. Raw result archive SHA-256:
e06753c606b53eaaa34fdda3e055d81dcea6a73d9709b119117fa5fa941d1766.

The three-file candidate, 53 added and 23 removed lines, was saved to
/workspaces/kprog-raw/worktrees-saved/kprog-aloop-20261203T154240Z/
by wt.sh drop aloop. Its detached worktree had no production commits.
See result.md for the next coordinator action.
