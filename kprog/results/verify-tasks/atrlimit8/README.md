# Arm64 Tracee comparison lowering

The continuation5 comparison candidate was ported onto `34bbd9c13e4ac45d430907e61fc4ac330d80118b`, retaining master's power-of-two carry comparison handling. The production change is 32 added and 6 removed lines in two arm64 generator files. Existing comparisons are expressed directly in B, preserving operand ranges, NZCV and incoming-edge behavior under the design's faithful interpreter requirement.

## Request results

Baseline: `arm64_qemu_corpus_19700101_000002_713901` and the retained atrlimit7 results. The named five-program group had 0/5 accepted. This step's three stock-verifier loads have 1/3 accepted. Two requests failed B generation. Recorded acceptance in the named group is 0/5 before and 1/5 after, with no accepted program lost among them. The coordinator's master census supplies application-wide and all-program counts.

| Request | Before | Candidate | Processed |
|---|---|---|---:|
| post-1Pr8DN | refused, exploration limit; atrlimit7 function metadata refusal | accepted | 8,823,508 |
| post-tEHD9B | refused, exploration limit; atrlimit7 function metadata refusal | refused, exploration limit at B1132 | 16,777,217 |
| post-BYpc61 | refused, exploration limit | error: fatal error: error in backend: Branch target out of insn range | no load |
| post-JKA8lH | refused, exploration limit | error: fatal error: error in backend: Branch target out of insn range | no load |
| post-xKDiTz | refused, exploration limit | refused, exploration limit at B250708 | 16,777,217 |

Each of the three generated B objects was loaded exactly once on spark-9773 in its existing arm64 kernel. The func_info mismatch did not recur. post-1Pr8DN's verifier stack depth was 432 bytes and post-tEHD9B's was 136 bytes. post-xKDiTz's verifier stack depth was 464 bytes. No previously accepted request in this five-request group became refused.

The stock checker's refusal for post-tEHD9B is `BPF program is too large. Processed 16777217 insn`. In the saved B1098-B1132 excerpt, B1107 branches on a masked scalar and B1114 branches on a bounded offset; B1130 stores a halfword through event_data_map and B1132 masks r9. The checker reaches its exploration limit. This step establishes no P-side defect. post-xKDiTz also reaches 16,777,217 processed instructions. Its B250653-B250708 excerpt checks byte-sized tag fields from a stack word before the refusal at B250708. Its P-side status remains unresolved. The two branch-range compiler errors occur before B emission and are not checker verdicts.

The summary helper initially prints post-1Pr8DN as refused because it treats `libbpf: elf: skipping unrecognized data section(6) .native_lab.rodata` as a refusal. Its loader JSON has rc=0 and status=accepted, stdout says accepted, and the verifier records 8,823,508 processed instructions. `results.tsv` records the actual load verdict; the raw helper output remains intact.

## Validation and provenance

Comparison/NZCV checks passed 4,840 cases. Shifted-bound/NZCV checks passed 145,920 cases. Shifted-bound incoming-edge and width/condition incoming-edge checks passed 48 cases each. The candidate preserves the current power-of-two CS exclusion. `git diff --check` passed.

Loads used unchanged `kprog/verify/verify_guest.py` at `8991e944c9c63730bac0b60e84d43ad8ffc7a415`; gen.py identity is `7af777daa2130dff6b77289e410a0e3e1cdbb473`. The verify-b SHA-256 is `9e2a2f824b3663bab7ceb995fb6ee0817862ff8cc9a4e8172a2d8ecb537d044e`; kernel Image SHA-256 is `0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265`. Source and B hashes are in `source-validation.json`. No verification-tool source changed in this step.

Raw artifacts, request rows, input manifests, logs, loader JSON, candidate patch and full compiler diagnostics are in `/workspaces/kprog-raw/atrlimit8/`. The production commit immediately preceding this receipt commit identifies the candidate; its source base and precise diff are retained there.

## Next step

Start with `generation-summary.json` and `gen-large/*/cache.json` in the raw directory to address LLVM BPF's branch-target range failure for post-BYpc61 and post-JKA8lH, then generate changed B and load each emitted object once. Start the post-tEHD9B continuation from `post-tEHD9B-refusal.txt` and `gen-small/*post-tEHD9B/trusted_arm64.bpf.o` to map the branching byte-store expansion to P. Start the post-xKDiTz continuation from `post-xKDiTz-refusal.txt` and `gen-large/*post-xKDiTz/trusted_arm64.bpf.o`. Keep both checker refusals recorded until their causes are established. Retained B are not reloaded for reconfirmation.
