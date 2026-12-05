# arm64 Tracee state-growth analysis

The three requests at source 69d855a9171d6f5612ab0d03e920f6c6d92c3a85 generated successfully and received first-load refusals at the instruction-processing limit. These records retain the completed agenerr8 loads with verification source c65d03ba6587a59916d4e33853e8757c12664b10. This session performed zero generation and zero loads at collection.

Tracee named cohort: generated 3/3 -> 3/3; accepted 0/3 -> 0/3; refused 3/3 -> 3/3. Existing earlier verdicts remain attached to their source and bytecode.


The histogram covers twelve receipt/request pairs and nine unique retained logs. agenerr7 reuses agenerr6 logs. The per-instruction TSV files count printed instruction indices; histogram.json retains the samples and summary lines, and summary.tsv gives one row per receipt/request. All nine logs contain zero `from A to B` lines. For post-BYpc61 and post-JKA8lH, all 2,964 printed indices in agenerr6/agenerr8 occur once. The post-xKDiTz maximum visible frequency is 16 at B28265, B28266, B28268, B28269 and B28270.

The retained verification source c65d03ba6587a59916d4e33853e8757c12664b10 sets `opts.log_level` to `1 | 4` at kprog/libnativeloader/src/native_loader_trusted.cpp:3011. Each log reports required capacity below the allocated capacity. The summaries report a maximum of 163 states per instruction for post-BYpc61/post-JKA8lH and 128 for post-xKDiTz. They do not associate these maxima with instruction indices. A visible instruction frequency is a count of printed lines, not the internal state count. These retained logs therefore cannot locate the instruction with 163 states or its dynamic incoming joins.

source-mapping.json records static predecessors and correspondence recovered by rendering source from retained native proof objects at source 69d855a917. No B was generated. The visible post-xKDiTz repetition is inside the translation of P helper call at 0x333c (`bpf_probe_read_user`); B28268 receives static edges from B28264 and B28266. The processing-limit stop for post-BYpc61/post-JKA8lH, B8146, corresponds to P 0x301c (`ldr x9, [x9]`), with static predecessors B8118 and B8145. post-xKDiTz stops at B20377, corresponding to P 0x42c4 (`ldr x9, [x8]`). The stop indices and visible repeated indices are distinct evidence from the unlocated maximum-state instruction.

candidate-comparison.json compares agenerr6 source 179dd10f28 with agenerr8 source 69d855a917 using bsame.py and disassembly. All three objects are different. Each has exactly one changed disassembled instruction: `r1 = r1` becomes `r1 &= 0x3e` at B5249 (post-BYpc61/post-JKA8lH) or B8505 (post-xKDiTz). The recorded instruction-processing and state summaries for the two versions are equal. Each version retains its own earlier first-load refusal. No repeated load was performed.

The state-growth origin remains unresolved because the retained log format omits the per-state transitions needed by the requested localization. No production fix or landing was made. The worktree was saved and removed with wt.sh drop agenerr6; drop.log records the saved patch directory. Raw disassembly and diagnostic scripts remain under /workspaces/kprog-raw/agenerr9/.
