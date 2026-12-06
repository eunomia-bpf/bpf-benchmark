Full-run instruction-count diagnostic collection

Named request: arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r.
Retained production candidate: 141536d2258ca6e536d6f09480e259a016813ba7 — Share counted byte-copy cleanup across native exits (unlanded).
Predecessor receipt: 662f7db52e34800d8ea60f3602a124acb95902c0.

Read aframe235 driver results and summarized its indexed refusal with vlog.py: B28937, processed 16777217, stack 464+32 bytes. vindex lookup finds exactly one retained load. No claim, verdict load or generation was repeated. BTF maps B28937 to generated line 56759: ARM64_OP_LOAD of 64 bits, native X8 destination and X8 base, offset zero. This is the instruction at exhaustion, not an aggregate cause.

The first two diagnostic setup attempts stopped before B was loaded. Tracefs reports "The symbol is not unique" for registration on verbose. The second attempt retains the exact error, kallsyms address ffff8000802c4d80 and guest output. Their archives and logs remain under /workspaces/kprog-raw/aframe237/ and /home/yunwei37/kprog-verify/aframe237[-setup2]/. The third runner registers the probe by its captured runtime address, and again requires setup to succeed before loading B. No measurement is inferred from either failed setup.

Prepared one separate diagnostic on the retained B and original map context, 16 GiB guest, with Image/B/verify-b identity assertions. It uses level 1 plus statistics, a 16 MiB rotating buffer, and three tracefs histograms on verbose. Level 1 omits precision-backtracking copies of the instruction prefix. Histograms count normal dispatch plus both pruned-visit formats across the run; table size is 131072. Coverage is reported complete only with all three histograms, zero histogram drops, zero probe misses and 16777216 counted visits; the terminal complexity-limit entry is separate. The stock checker, kernel, native program and retained verdict stay unchanged. The scripts pass local syntax checks and the histogram parser check. Guest registration and count coverage have their own recorded outcomes.

Status: address-based diagnostic collected; full-run coverage not established. Relay status: {"1": {"rc": "0", "output": "-rw-r--r-- 1 yunwei37 yunwei37 1656632 Dec  6 12:33 /home/yunwei37/kprog-verify/aframe235/ws/kprog-raw/aframe235/gen/arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r/trusted_arm64.bpf.o\n"}, "2": {"rc": "0", "output": "2036458\n"}, "3": {"rc": "0", "output": "2036800\n"}, "4": {"rc": "pending", "output": ""}}.
No production change was selected or landed. The unused aframe237 worktree was saved and dropped at 20:40Z.
Counts before -> after: named Tracee 0/1 -> 0/1; Tracee 139/169 -> 139/169; arm64 263/349 -> 263/349. Application counts are the supplied census totals; no census was run.

Exact next step: Read diagnostic-setup3/guest.log and diagnostic-setup3/counters. Correct a setup failure before a diagnostic load; if a diagnostic ran, retain it and its coverage evidence without repeating it. No compiler change is justified by partial counters. Keep the indexed verdict.

Workspace PIDs: {"server": "344888", "collect3": "345567"}. Remote PID/log: /home/yunwei37/kprog-verify/aframe237-setup3/worker.pid and worker.log, once relay request 4 executes. Raw output: /workspaces/kprog-raw/aframe237/. Expected archive: aframe237-setup3-diagnostic-result.tar.gz. The finite collector deadline is 20 minutes from its startup. Expected collection is within 5–15 minutes after Spark starts, subject to probe overhead. It analyzes and commits the completed collection and stops only this task's transfer server; it also stops that server at its deadline. Inspect remote worker and guest logs before restoring the server on 10.42.1.20:20237 or dispatching a continuation. Preserve an already-started diagnostic.
Blocker: diagnostic setup/coverage requires inspection.

Collected diagnostic: {"full_run_coverage_validated": false, "counted_visits": 0, "distinct": 0, "events": {}, "probe_misses": {}, "histogram_drops": {}}
