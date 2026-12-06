# xframe126: byte-prefix native frame release masks

Request post-0s9h2j at 968c643399 was refused at B455718 after 16,777,217 processed instructions. Its 458,419 slots and 480-byte rounded frame chain meet the requested layout. The completed xframe125 indexed verdict was read without another ordinary load. Verification source: 42fcceacadeccb063f960d8a1beeaca6b036c403.

One state-log diagnostic of that retained B captured 673,445 instruction visits. The shared release helper holds 572,210 of them; directly attributed native sites in P0x1400–P0x1640 hold 87,784. These sums cover the retained rotating log, not all 16,777,217 processed instructions. Native mappings use exact BTF source-text matches, uniquely resolved nearby matches, and recorded unattributed lines. The helper call-site table attributes visits to captured pseudo-calls. The five largest region sites hold 454,460 captured helper visits:

| Native instruction | Caller instruction | Captured helper visits |
| --- | --- | ---: |
| P0x1577 | B67423 | 136563 |
| P0x157b | B67535 | 135660 |
| P0x157c | B67658 | 91853 |
| P0x1553 | B67167 | 45192 |
| P0x1563 | B67324 | 45192 |

Candidate 5364e16c9c changes their shared helper together. For arenas containing full words, byte prefixes saturated to [0,8] form each retired-byte mask for aligned and unaligned endpoints. All unretired bytes keep their values; retired bytes retain independent unconstrained byte domains. The existing partial-arena tail lowering remains. Four global clamp branches replace the per-word and per-byte conditional structure. This follows design.md's faithful ISA interpreter specialization before stock checking and makes no post-verification transformation.

The standalone 248-byte helper compilation records 595 -> 4 conditional jumps and 3055 -> 1531 instruction slots. All 121 focused frame-lifetime and release tests pass. The interval test covers every byte alignment, reversed/empty intervals, four observed word patterns, distinct untouched-byte values, and signed endpoint extremes with undefined-behavior instrumentation. The load-driver Python syntax and pipeline shell syntax pass.

The predecessor worktree was saved and dropped. Candidate recovery commits are 70044015fd, 97be8168c3, 5710d3191a and c12ab98066 in the xframe126 task worktree. Candidate 5364e16c9c remains unlanded pending its generated B verdict. The active pipeline generates only post-0s9h2j, compares against the retained 968c643399 B with bsame.py, stops on same/retained/busy, and loads a reserved changed B once with the standard checker outside the generation memory limit. Each actual ordinary verdict is added to the shared index.

Counts before -> after: Tetragon named 0/33 -> 0/33, application 68/116 -> 68/116; Tracee named 0/19 -> 0/19, application 132/165 -> 132/165. These are the retained task census counts; the new candidate has no verdict yet.

Raw evidence: /workspaces/kprog-raw/xframe126/. The diagnostic full-state log is compressed. Pipeline outputs: next/generation.exit, next/bsame.log, next/candidate-layout.json, next/claim.log, next/load.json, next/verdicts/ and next/pipeline.finished. See result.md for active processes and the exact continuation.
