Tracee post-xKDiTz: keep the proven generic copy index interval

Prior B at candidate 6915659a00 was refused at B53312 after 16777217 processed instructions, max_states_per_insn 80, total_states 1459220, peak_states 33145, stack depth 392+0; rounded frame chain 416 bytes. BTF maps the refusal to the generic fused byte load following the P0x4818 subtraction. The retained previous B at b5b0e03984 was refused at B51793 / P0x46d8, processed 16777217, total_states 1452003, peak_states 33820. first-refusal.json keeps both records and the source mapping.

Candidate bc65207e95 applies the existing proven mask to the generic bounded iterator index before writing the native counter. Every executed iterator index is below the masked native bound, so its value is unchanged. Native memory access order, first-zero exit, normal exhaustion and flags are preserved. Prerequisite candidates 24735196fe and 297345fe3c restore the bounded-copy lowering and bound materialization from agenerr165 onto current master. The four native/iterator copy and stack-coordinate tests pass. This follows the faithful interpreter and ordinary stock analysis specified in kprog/docs/design.md.

Only arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz is generated. The current verdict index has 86 records and zero acceptances for that request. Earlier accepted requests receive zero generation and zero load. Source and verification commit: bc65207e9503f9a172d3c0dc83f862ff174714e0. Generation alone uses the 6 GiB limit. The pipeline compares B with the latest retained B using bsame.py's first word, skips retained or busy claims, records a frame chain above 512 bytes without loading, and otherwise permits one changed-B load under vindex. Its 16 GiB guest runs outside the generation limit. On acceptance it lands the task worktree; on refusal it saves and drops it. No timing or paper work is included.

The diagnostic capture of retained B at 6915659a00 completed: 582325 instruction records and 15853 distinct instructions. The most visited B54359 / native region P0x4934 has 270 visits; B52408 has 260. At B54365, R3 has scalar identities with intervals 0..4094 or 1..4094; at B54364, destination R2 and fp-344 have varying map offsets. These are observations from the retained rotating prefix. The indexed refusal is unchanged. The capture transfer server and collector have exited.

Completed stage: saved-and-dropped.
/workspaces/kprog-raw/agenerr166/results/agenerr166-000/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz.log.gz	refused	B42632	BPF program is too large. Processed 16777217 insn	processed=16777217	stack=392+0

Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1.
First-load transfer server stopped after collection.
NEXT: map the new first refusal in completion-summary.json through its BTF and candidate.c.gz; use the agenerr166 diagnostic evidence for 6915659a00 to compare the live copy index. The candidate was saved and its worktree dropped. Retained verdicts stay with their B.
