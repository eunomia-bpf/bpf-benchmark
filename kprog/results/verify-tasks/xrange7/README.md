# x86 range identity and scalar-lane preservation

The named cohort contains 15 Tracee requests and two Tetragon requests. The range-identity candidate generated all 17. Canonical comparison against the retained narrow candidate found 16 changed B and one unchanged accepted B, post-q9evfW. Each changed B was loaded once; the unchanged B retained its aligned-pilot acceptance. The pilot was generated at 9137c6c2a53c43078c82d3ddff2c6c8175a2c56c and accepted after processing 599263 instructions. No accepted named request was lost.

| Application | Before accepted | Range identity accepted | Refused after |
|---|---:|---:|---:|
| Tracee | 0/15 | 1/15 | 14 |
| Tetragon | 0/2 | 0/2 | 2 |

The landed production commits are b5e2ec6604 (source affine guard and low-word identity), 73496cd690 (exact byte and halfword masks), and 0b5cf44be7 (aligned masked comparisons). They correspond to saved candidate commits 5628fb2724, 52210cfbe3 and 9137c6c2a5. The three files contain 141 additions and one deletion. They implement design.md compilation step 2: specialize the faithful interpreter to P and submit B to the stock verifier. Source values, register effects and branches are preserved.

Integration with the concurrently landed guarded-read pass introduced a duplicate local counter name. Commit 47aa8cd557 separates those names. The worktree build and shared packet-bounds rebuild completed successfully. The range-identity loads used verification-tool commit 2bd897813666ac8b475ef08c9d874681cc8c03e8. The scope above is the named cohort; this receipt contains no new application-wide census.

identity-programs.tsv records the first refusal, B index and processed count per request. identity-comparison.tsv records the canonical comparisons; identity-gen.sha256 and identity-verdicts.sha256 bind retained artifacts and logs. Raw outputs remain in /workspaces/kprog-raw/xrange5/. causes.md preserves the predecessor instruction diagnoses. gze-evidence.md distinguishes the current byte-first loss of finite table values from the six frozen programs' separate type-14 native overread.

Current continuation: pass 2 now carries contained scalar stack lanes from the same saved value. The existing 64-bit Tetragon length bound reaches a later 32-bit load, and a stored literal terminator reaches Tracee byte loads. Pointer cells retain exact full-width reads. Existing write and lifetime invalidation applies. The candidate is in the xrange7 worktree, with raw output in /workspaces/kprog-raw/xrange6/. The scalar-lane checks pass 163 cases with compiler warnings treated as errors. Its 17-program generation and canonical comparison are running.
