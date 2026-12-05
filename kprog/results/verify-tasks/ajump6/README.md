# arm64 Tracee nested-fill branch-state measurement

Named Tracee cohort: accepted/refused 0/2 and 2/2 before; accepted/refused 0/2 and 2/2 after. Two B were generated, both differed by bsame, both acquired a first-load claim, and both received one stock-checker load on spark1/KVM. Other applications had zero generation and zero loads. Application-wide totals remain with the coordinator census.

Candidate commit 58cbf3c3d37ff1dfddd721841a904971209e62a9: Bound arm64 fill iteration by the proven native length. Production diff: 50 insertions, 4 deletions across four files, including three freeze-open evidence rows. It restores the saved nonwrapping copy-count specialization and replaces the inner fill iterator's constant end plus early exit with its proven native word count. The caller's source-state bound is at most 2^23 bytes, so the 32-bit conversion and signed numeric-iterator endpoint preserve its value. Zero length, all remainder bytes, stores and helper clobbers are preserved. The helper layout remains unchanged. The candidate was saved and dropped, with zero production landings.

| Request | B at 3fbe795c09554fafc72df053ae6f321824a14d81 | B at 58cbf3c3d37ff1dfddd721841a904971209e62a9 |
| --- | --- | --- |
| post-djjiwy | refused, B5875, 5,437,260 processed, stack 448+24 | refused, B4801, 5,081,212 processed, stack 448+24 |
| post-zxoS6w | refused, B4384, 5,106,531 processed, stack 440+24 | refused, B3850, 5,291,288 processed, stack 440+24 |

All four verdicts report the sequence of 65,537 jumps. Both candidate refusal indices map through BTF to ARM64_SIM_L_NONSTACK_BOUNDED_MEMSET(4095). Request contexts, claims, identities, verdict-index additions and log paths are in records.json and /workspaces/kprog-raw/ajump6/results/ajump6-000/. The verification driver is pinned to 58cbf3c3d37ff1dfddd721841a904971209e62a9; the Spark Image and verify-b hashes match the retained identities.

The inherited diagnostic archive was extracted into /workspaces/kprog-raw/ajump6/capture/. analyze.py completed: 812,682 captured instruction visits, 265 distinct indices. The rotating capture is a suffix of the complete execution. It contains zero explicit pending-branch push records, so exact pending-stack push counts are unavailable. Conditional visits are recorded separately:
- B4572: 8,907 visits, numeric iterator null-result branch.
- B5837 and B5838: 6,679 visits each, word-index maximum and native word-count comparisons.
- B4678: 6,679 visits, P0xd34 directory-type comparison.
- B5854 and B5859: 4,454 visits each, fill-store dispatch.

The first three fill indices map to P0xd28 inside the P0xb10 path loop, generated C line 10731. Sampled R0 alternates null and a 4-byte numeric-iterator reference; R1 retains interval 0..510, R6 retains 1..511, and reference identities vary. B5854 samples contain R4 and fp-432 scalar identities with signed interval -32..0x7fffffffffffffdf. instruction-evidence.json preserves normalized states and BTF mappings; full samples remain in capture/histogram.json.

The bounded-fill macro passed 131,072 direct comparisons with memset: lengths 0..4095, four byte values, eight destination offsets, guard regions and one helper-clobber invocation. Python generation succeeded for both requests; whitespace checking passed. Generation used two processes, each under 6 GiB; guest loads used a separate 4 GiB Spark/KVM guest outside that limit.

Generation preceded the candidate commit with the same source contents. gen.json retains its reported base e942f8a455; source-identity.json records the resulting candidate commit and hashes. Existing gen.json files are preserved.

Saved candidate: /workspaces/kprog-raw/worktrees-saved/kprog-ajump6-20261205T142428Z/. Both verdicts are durably indexed. Spark worker completed and its guest powered off. Transfer server PID 942295 was stopped after collection. No background generation or load remains. Full-state logs remain gzip-compressed.
