Arm64 range cohort: candidate verdict collection

The completed arange113 pipeline generated both representatives at candidate 9fc9765c33ca89d2139013baddb64037c1319e9e. Generation, comparison, submission and worktree removal each returned zero. Both B differed from their retained arange110 objects under bsame.py. Each changed B was reserved once and loaded once, on Spark1 for 3JT6pR and Spark2 for 7d0EC6. The loads used kprog/verify from 9fc9765c33 and verify-b SHA256 3f6f5697d60044a7aeefc7112d588ad3683fb0194050c7e54616c12ef18c7b8c. This session collected completed results and performed read-only index lookups; it started no generation or load.

| Request | Application | Candidate verdict | First refusal | Processed instructions | Recorded stack |
| --- | --- | --- | --- | --- | --- |
| 3JT6pR | Tetragon | refused | B165635 | 16,777,217 | 416+0 bytes |
| 7d0EC6 | Tetragon | refused | B165635 | 16,777,217 | 416+0 bytes |

Both logs report the processing limit, with max_states_per_insn 47, total_states 596276 and peak_states 929907. At B165635 the checker processes `if r4 > 0xfff goto pc+1`. BTF attributes B165561 through B165640 to the generated two-byte source-load macro at line 8832. Exact native-instruction-form matching and disassembly of each retained proof object identify P0xbf8, `ldrh w8, [x2, w10, uxtw]`. instruction-evidence.json records the BTF rows, native disassembly, object identities, checker statistics, final instruction context and index keys. This locates the processing-limit endpoint; a frequency claim about that instruction requires a state capture.

Both result archives passed the predecessor collector's input identity, guest kernel identity, verify-b identity and result-member hash checks. The kernel Image SHA256 is 0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265. vindex add recorded each refusal, and this session's lookup returned retained for both. Raw verdict logs and guest identities remain under /workspaces/kprog-raw/arange113/results/arange113-001/ and arange113-002/. verdicts.json preserves both complete collected records. B at 829343184d keeps its earlier refusals; B at 9fc9765c33 has these new refusals.

Counts before -> after: Tetragon 0/15 -> 0/15; Tracee 0/6 -> 0/6; representatives 0/2 -> 0/2. The nineteen other requests remain ungenerated. Candidate stack 9a8ceeddb2 and delta 9fc9765c33 remain unlanded; the pipeline saved and removed worktree arange113 at /workspaces/kprog-raw/worktrees-saved/kprog-arange113-20261206T035036Z. No production change, task worktree, timing run or paper edit was made in this session.

Completed endpoint: both first refusals are retained and mapped to native instruction evidence. Exact next step: run one logging-only rotating state capture for retained 3JT6pR B at 9fc9765c33 using the existing arm64 diagnostic path, without an ordinary verdict reload or regeneration. Histogram the copy-tail source-load region, including B165561-B165640 / P0xbf8, and map the most frequently visited instructions and differing scalar states. Use that measured site to select the next semantics-preserving lowering change. Keep the indexed refusals attached to these B. The nineteen other requests proceed only after a candidate gains and lands.

Blocker to landing: neither representative gained acceptance. Collection and instruction mapping are complete, with no pending generation, guest job or transfer needed for this step. The predecessor transfer server PID 439420 remains a service owned by arange113.
