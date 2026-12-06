# Joint candidate regional and terminal evidence

Candidate `0ea653a4fb1c1bf2ad596c53fb121a6c0e29c580` remains refused for requests `post-13aOPX` and `post-1O5BCt`. Read-only index lookups returned retained refusals for both. Tetragon retained landed acceptances remain 0/14 before and after this task; other applications were untouched. This task performed zero generation, zero ordinary loads and zero diagnostic loads. No production change or task worktree was made.

The predecessor's single diagnostic finished at 2026-12-06T17:06:17Z with driver exit 0 and analysis exit 0. Its terminal counters are: processed 16,777,217, limit 16,777,216, max_states_per_insn 58, total_states 778,007, peak_states 3,561, mark_read 0; frame 504 bytes. The processing-limit message follows last logged B30564, which maps directly to native P0x1d30 (`r1 &= 15` in B, part of the native four-byte store). The checker increments its processed counter before emitting the next instruction record; B30564 is recorded here as the last logged instruction, consistent with the earlier receipt. Instruction encodings and source mapping are retained separately.

The 1,073,741,823-byte rotating capture contains 651,472 instruction records across 1,923 B indices, 3.8831% of the processed count. The P0x1d00-P0x2400 region accounts for 610,544 captured visits (93.7176% of the capture). Its 178 sites are listed in `native-region-counts.tsv`; direct BTF attribution is distinguished from nearest-preceding native attribution.

| Native site | Captured visits | Direct BTF visits |
| --- | ---: | ---: |
| P0x1d30 | 45,194 | 45,194 |
| P0x2104 | 23,783 | 23,783 |
| P0x20b8 | 18,750 | 10,726 |
| P0x1f5b | 17,289 | 14,916 |
| P0x211d | 16,296 | 10,185 |
| P0x1f53 | 15,933 | 14,916 |

Native stack restores account for 279,902 captured regional visits and the native store accounts for 45,194, totaling 325,096 (53.2469% of this captured region). Twenty-one native sites account for 307,236 captured regional visits (50.3217%). These are captured counts, not estimates of full-run counts.

The requested full-run per-site processed counts cannot be derived from the retained checker logs. `print_verification_stats` emits aggregate counters, without a per-site visit table. `max_states_per_insn` is a maximum of cached `states_cnt`, not a count of visits to an instruction. The rotating logger overwrites preceding records and preserves the terminal records. `diagnostic-evidence.json` includes source hashes, numbered excerpts, terminal counters, all captured B counts and hashes of the retained inputs. The current kernel source commit is recorded as source evidence, rather than an additional assertion about the guest build identity. The normal diagnostic loader log copied the beginning of the returned buffer and lacks the terminal footer; terminal totals come from the full capture.

`analyze.py` streamed the retained compressed capture once, independently matched every histogram counter and checked the terminal fields, frame and B hash. The measured stop is the processed-instruction limit; full-run majority sites remain unmeasured. The next implementation step uses the retained native proof and stack facts to inspect the remaining joint fixed-slot restore/publication lowering at the captured sites, establishes native semantic equivalence, and produces a changed candidate before generating the two refused representatives. Each changed B then follows bsame, index claim and one permitted load. No further diagnostic or ordinary load of this retained B is needed. Raw data remain under `/workspaces/kprog-raw/xtetlimit118/` and `/workspaces/kprog-raw/xtetlimit120/`.
