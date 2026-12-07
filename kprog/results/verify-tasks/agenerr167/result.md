Tracee post-xKDiTz: preserve the dominating native destination mask

The existing bc65207e95 B was refused at B42632 / P0x3b6c after 16777217 processed instructions, max_states_per_insn 85, total_states 1458355, peak_states 31294, stack depth 392+0; rounded frame chain 416 bytes. The earlier 6915659a00 B was refused at B53312 / P0x4818 after 16777217 processed instructions, total_states 1459220, peak_states 33145. Those verdicts are retained without another claim or load. Previous servers and collection processes have exited.

Candidate 6fd8a9f7e9b23ccbd38a60a59ccacaf47fde516b retains the bounded-copy prerequisites from 24735196fe, 297345fe3c and bc65207e95. Its new change materializes the unchanged scalar mask when a W AND immediately dominates a full-width native ADD with no alternate entry. This represents the copy destination at P0x4928 as one base plus the masked offset defined by P0x4924, preceding the captured copy region at P0x4934. The existing tag policy, address bits and NZCV are preserved. It follows the faithful-interpreter sentence of kprog/docs/design.md. Six copy and address-coordinate tests pass, including destination aliases, all tag classes and 64-bit wraparound.

Only arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz is generated. The retained index has 87 records and zero acceptances for this request. Earlier accepted requests receive zero generation and zero load. Source and verification commit: 6fd8a9f7e9b23ccbd38a60a59ccacaf47fde516b. Generation alone uses the 6 GiB limit. The pipeline compares B with its latest retained B using bsame.py's first word, skips same, retained and busy results, records a rounded frame chain above 512 bytes without loading, and otherwise reserves and loads a changed B once. The 16 GiB guest runs outside the generation limit. An accepted candidate is landed; a refused candidate is saved and dropped. No timing or paper work is included.

Completed stage: saved-and-dropped.
/workspaces/kprog-raw/agenerr167/results/agenerr167-000/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz.log.gz	refused	B52010	BPF program is too large. Processed 16777217 insn	processed=16777217	stack=392+0

New B: processed 16777217 insns (limit 16777216) max_states_per_insn 85 total_states 1455649 peak_states 31294 mark_read 0; stack depth 392+0.
First refusal B52010 maps to /* 0x4684: mov x12, xzr */; 	ARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_MOV_REG, ARM64_X12, ARM64_XZR, ARM64_REG_NONE, ARM64_REG_NONE, ARM64_WIDTH_64, 0, 0);.
Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1.
Transfer server stopped after collection.
NEXT: read completion-summary.json and first-refusal.json for B at 6fd8a9f7e9; if it reaches the processing limit, capture that B once to locate the remaining repeated address state, then change only the measured lowering. The candidate is saved and dropped.
