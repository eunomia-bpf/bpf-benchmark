# arm64 Cilium entry packet-guard translation

Run: `apacket/gen-v4`, completed 2026-12-03. Each of the 27 requests with P has a newly generated B and one stock-verifier load in the existing Spark KVM guest. The guest exited after completing its remaining 23 loads. The four affected loads and the remaining application loads have separate retained archives.

| Application | Recorded baseline accepted | Candidate accepted | With P | Accepted lost |
|---|---:|---:|---:|---:|
| cilium | 10 | 11 | 27 | 0 |

Baseline: `kprog/results/verify-baseline-arm64-20261202/apps/cilium/`, generated B at `d046ba65a7`. Its additional request without recorded P remains outside the 27-request count. `verdicts.tsv` records every request, verdict and native/B/log digest.

| Named program | Baseline | Candidate | Candidate verifier location |
|---|---|---|---|
| tail_handle_ipv4_cont | refused | refused | B 1540: stack write at R10 -544, size 8 |
| tail_ipv4_to_endpoint | refused | refused | B 6786: packet read at offset 22, range 0 |
| tail_no_service_ipv4 | refused | accepted | accepted |
| tail_ipv4_policy | refused | refused | B 6381: u32 store through trusted_ptr_sk_buff +168 |

The later packet read in `tail_ipv4_to_endpoint` corresponds to native `0xac48`. Native `0xac08` reloads len/data_len, `0xac10` compares headlen with 34, `0xac14` branches backward on insufficient length, and `0xac1c` reloads data. This subsequent guard remains a translation follow-up. The stack write and SKB field store remain separate compiler diagnoses. No P-side diagnosis was established for these three programs.

The candidate preserves the entry symbol during map-binding setup, tracks len/data_len through independent instructions, supports the subtraction result in either destination register, and retains the checked data pointer until the native data load. It follows design.md step 2: specialize the faithful interpreter to P, compile the resulting C into B, and submit B to the stock verifier.

Source base: `e9d0bfd40b5b840144b41f04541f06d8fba139a6`.
Candidate generator SHA-256: `28fb18d37ed9a15db6531a17320c7afc2ee9285a3cb3e9bd0ad24ea8ea3f11df`.
Patch SHA-256: `4c24b32f315b7ac10189b2c312b3d4c0b1edd5ced6215cf6bb50bac3fa90ad58`.
Verification implementation commit: `90eb95b995f2dd20e4f33995d7b83b62bc32ca9f`.
`source-v4.txt` retains the implementation, loader, packet-bounds binary and kernel image digests. All 27 generation receipts name the source base and the same +86/-63 generator change.

Validation retained 31 matcher regression cases, four render checks, and a clean `git diff --check`. The render checks cover the named programs, their native input digests, all native labels, and deferred assignment of the checked pointer. Return addresses and resolved indirect code targets are included in the renderer's incoming-entry set.

Raw data: `/workspaces/kprog-raw/apacket/`. Candidate B objects are in `gen-v4/`; verdict JSON and compressed logs are in `verdicts-v4/`. The `affected-v4-results.tar.gz` and `application-v4-results.tar.gz` archives retain all candidate loads. Earlier candidate runs and their records remain in the same directory.

Production patch: saved, not landed. The requested `csub/commit.sh` fixes its working directory at `/workspaces/repository`; the task instructions require production edits and commits in the isolated worktree. The direct instruction permits commits only through that helper. This receipt is committed through the helper after closing the worktree.

Reviewed patch: `/workspaces/kprog-raw/apacket/candidate-reviewed.patch` (+86/-63 production lines).
Worktree save: `/workspaces/kprog-raw/worktrees-saved/kprog-apacket-20261203T005159Z/`.
The `apacket` worktree was saved and removed at 00:51:59 UTC, within its three-hour TTL.

Next: provide a worktree-compatible commit path, land the saved candidate, and continue the three recorded compiler refusals and the coordinator's master census.

## Continuation apacket3, 2026-12-03T01:13Z

At master `b246c22b65`, the retained patch applies cleanly and the generator's baseline blob remains `83db2143501ad95ef4e55588c4fe143df621cdee`. The patch digest remains `4c24b32f315b7ac10189b2c312b3d4c0b1edd5ced6215cf6bb50bac3fa90ad58`. The existing application result is 10/27 accepted before and 11/27 with the retained candidate; the four named requests are 0/4 before and 1/4 with that candidate. These are the retained gen-v4 results.

The current direct instruction permits commits only through `csub/commit.sh`. That helper changes directory to the shared repository and updates `refs/heads/master`, while the current task contract requires production changes and commits only inside its isolated worktree. Production landing remains blocked on a permitted worktree commit path. The inspected worktree had no tracked edits and was saved and removed at 01:13:12 UTC, within its three-hour lifetime. The candidate and all recorded B objects and verdicts remain under the raw-data path above. No additional generation or loading run was performed in this continuation.

Next: enable the isolated-worktree commit path, land the retained entry-guard correction, and assign the remaining stack-slot, later packet-guard and SKB-field translation diagnoses by request id: `post-1L7O9v`, `post-BBum6c` and `post-tPFH2B`. The existing evidence establishes compiler diagnoses for those requests; their P-side cause has not been established.
