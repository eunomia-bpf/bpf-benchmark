aframe319: scoped probe scratch implemented; generation and follow-through running.

Candidate fa0f4c7f92838a87be884a94c82b3a3eeb9542af: Keep arm64 probe results in values with scoped scratch storage. The candidate recovers prerequisite lowering from 8d3ac69962 and replaces address-taken output variables with scoped probe scratch. Widths, returned values, pointer tags and native flags are preserved. Candidate is committed in /var/tmp/kprog-worktrees/kprog-aframe319 and has not landed.

Checks: 48 probe loads across four widths and six tag paths passed; 4,096 packed-tag cases passed; four helper-provenance cases passed. A BPF fixture has two scratch allocas and two matched lifetime pairs; the first lifetime ends before the second begins.

Predecessor B at 8d3ac69962: frames 952/48 bytes, rounded chain 1,024 bytes, unloaded. Main-function memory-result allocations grew from 8 to 280 bytes against ba172398b5; a 128-byte capture object appeared; spills grew from 152 to 300 bytes. See frame-object-comparison.json.

Retained B at ba172398b5: refused at B98937 / P+0x1430 after 9,229 processed; frames 480/16 bytes, rounded chain 512 bytes. That verdict remains recorded with its B. No new checker load has been recorded yet.

Named application counts before -> current: Tracee 140/169 -> 140/169; post-HZ4h1r 0/1 -> 0/1; arm64 275/349 -> 275/349. Other applications retain their receipts.

Detached driver PID 1761232; generation PID 1761235. Logs /workspaces/kprog-raw/aframe319/generation.log and driver.log. Expected completion within 20 minutes of launch, including Spark relay when eligible. Driver records generated-checks.json, comparison.txt, completion.json, and a refusal mapping when loaded and refused. It compares retained B with bsame.py, skips an unchanged B, records and leaves a rounded call chain above 512 bytes unloaded, and otherwise uses the shared claim protocol before one stock-checker load. A named acceptance is landed with wt.sh; otherwise the candidate is saved and dropped. The driver commits its completed receipt and updates this result file.

Exact next step: Read /workspaces/kprog-raw/aframe319/completion.json once after PID 1761232 exits; summarize any new load using vlog.py and finish only an incomplete step. If above the frame limit, compare scoped scratch allocations and capture.compact with frame-object-comparison.json before the next source-preserving lowering change. If refused, use refusal-mapping.json and the processed count next to the retained B98937 / P+0x1430 / 9,229 record. Keep every recorded verdict with its B; do not repeat a claim or load.
