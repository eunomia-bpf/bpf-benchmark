Tracee post-xKDiTz: iterator-exhaustion candidate verdict and next state capture

Candidate 45659c9865 restores the bounded-copy and stack-coordinate prerequisites. Candidate b5b0e03984 preserves the native copy bound at iterator exhaustion. Both remain saved; this step makes no production change and creates no worktree.

The agenerr163 pipeline completed comparison, one claim, one stock-checker load and durable indexing for request arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz. bsame reported different executable content. Source and verification commit: b5b0e0398469b1f2720885a27645f6d81eb1835e. This step read the completed output without repeating its claim or ordinary load. The earlier accepted requests receive zero generation and zero load.

The first refusal for B at b5b0e03984 is B51793 / native P0x46d8 (add w8, w8, #1), at the processing limit. The BTF/source mapping is in first-refusal.json. The earlier B at d4a1604848 retains its refusal at B50144 / P0x4314 (ldr x8, [x8]).

| Source commit | Processed | Max states/instruction | Total states | Peak states | Stack bytes |
| --- | ---: | ---: | ---: | ---: | --- |
| d4a1604848 | 16777217 | 84 | 1453014 | 31606 | 392+0 |
| b5b0e03984 | 16777217 | 80 | 1452003 | 33820 | 392+0 |

The processing limit is 16777216. The candidate's conservative rounded frame chain is 416 bytes. Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1.

One rotating diagnostic capture of B at b5b0e03984 is running on spark1 (remote PID 2203916), separate from its retained indexed verdict. The capture checks the exact B, checker, source metadata, map shapes and kernel image hashes against agenerr163's retained input manifest. It uses the existing 16 GiB guest and starts no timing work. The capture driver, transfer server, BTF mapper and analyzer are retained under /workspaces/kprog-raw/agenerr164. The generated source needed for mapping is retained there compressed. The previous capture at d4a1604848 recorded 522146 instruction records; its cleanup sites at P0x4934 and P0x428c/0x44c4/0x46fc had 267 and 263 visits respectively. These visit counts describe that capture's retained prefix.

Capture server PID 1495399, port 35961, address 10.42.1.20. Relay launch agenerr164-1; remote directory /home/yunwei37/kprog-verify/agenerr164. Expected finish 2026-12-07T12:17:16.608801+00:00 (estimate). Expected archive /workspaces/kprog-raw/agenerr164/agenerr164-diagnostic-result.tar.gz. The collector records the remote PID after relay completion and analyzes the archive when present.

Collector PID 1496395; analysis.log, collector-state.json and completion-commit.log record collection and receipt completion.

Capture complete: 583386 instruction records, 15853 distinct instructions. Most visited B54255 / /* 0x4934: sub w15, w13, #0x1 */ has 292 visits in the retained rotating prefix. The indexed b5b0e03984 refusal is unchanged. Server stopped.

NEXT: read diagnostic-job.json and completion-summary.json; if the capture is still running, continue only after its archive arrives. Analyze with python3 /workspaces/kprog-raw/agenerr164/analyze.py. Compare histogram.json with agenerr163/instruction-evidence.json, including the current first refusal B51793 / P0x46d8 and previous B50144 / P0x4314. Restore 45659c9865 and b5b0e03984 in a fresh coordinator/wt.sh task worktree, change the next measured live value with native semantics and flags retained, run the copy/stack-coordinate unit checks, generate only post-xKDiTz under the 6 GiB generation limit, check the rounded chain <=512 bytes, compare using bsame.py first word, claim/load a changed B once, and land on a named gain or record its first refusal. No ordinary reload of an indexed B.
