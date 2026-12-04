# Copy and fill helper continuation

Master snapshot: `8bf07b2bc0c0187cbbf31984bb873c0ca9844e3a`. Verification launcher source: `508fd438b146880fc4b7de0b44b8087745cb7257`; verify-b source `270188eed92fbcc3152e253a90ba61b86371f2b1`, binary SHA-256 `3f6f5697d60044a7aeefc7112d588ad3683fb0194050c7e54616c12ef18c7b8c`.

Generated all 27 distinct targets and the accepted control: 21 earlier analysis-limit requests plus eight aframe31 handoffs, with post-BGQq50 and post-RWetOk shared by both lists. The master round performed 25 first loads; the shared index and matching B/context aliases supplied the other verdicts. Each actual verdict was added to the index. Counts below cover these named targets.

| Application (arm64) | Requests | Accepted before | Accepted after | Refused | Load errors |
| --- | ---: | ---: | ---: | ---: | ---: |
| tetragon | 2 | 0 | 0 | 2 | 0 |
| tracee | 25 | 0 | 1 | 24 | 0 |

The separate accepted control post-MK9IhI remains accepted through the shared index.

The inherited 16 KiB candidate `3fadc9f9850521930f85f4d0d09fcbdd8649b22d` recorded 19 refusals, two guest OOM load errors and the accepted control. Its saved worktree is named in candidate-summary.json. No checker verdict is assigned to either OOM.

Candidate `f0e0b369c0563053dd5929bba7457ba66becd723` moves the existing map-destination tag dispatch outside the zero-fill loop, proving the zero byte and bounded length independently. The native fallback, memory-tag transfer and clobbers remain. The compiled semantic cases exercised 32,784 combinations with runtime map/non-map tags, nonzero fills, zero lengths, exact bytes and untouched suffix. tag-programs.tsv records its regenerated programs, comparisons and actual load verdicts. Candidate disposition: saved by wt.sh drop copyhelper; zero acceptance gain among its changed and equivalent target B.

Three tag-more loads duplicated the final phase for post-tOqwks, post-FALQqL and post-7M3lwH: their candidate B and contexts equal the already in-flight master loads. The comparison used older indexed objects while the master verdicts were not yet indexed. Both actual rounds remain recorded in their separate identities and logs; completion.json records this execution error.

The direct byte-copy loops in native-copy-windows have a kernel-address sign branch, a native count bound and a first-zero exit. No independent nonfaulting stack/map source proof was established for a bulk replacement. Calls already using user-read helpers remain represented as calls. The page-boundary counterexample preserves the byte copied on the readable page and the untouched suffix after the first recovered zero; a failing whole-range helper clears that prefix. String helpers also change truncation/count behavior. Copy replacements were retained as their existing operations.

programs.tsv and tag-programs.tsv record refusal instructions and processed counts. checker-evidence.tar.gz retains register/branch windows, contexts, identities and compressed logs. source-windows.json reads source text directly from BTF line records. When the checker joins its capacity message to an instruction line, programs.tsv gives that instruction and keeps the original vlog index in programs.json.

No production change landed from this session. Both candidates are saved, and the accepted post-3Uazo3 verdict comes from the master source snapshot named above.

No kernel, native P, benchmark or performance setting changed. No performance run occurred. Runtime and worktree disposition are recorded in completion.json.
