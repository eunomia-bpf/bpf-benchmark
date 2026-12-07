Tracee post-LSEu4v pointer reload specialization

Production candidate af31b50f7133e49c536cbdd5791406b1c01696b0: Preserve proven map-value types in fixed native stack reloads. Continues saved candidate a7838ae922. Production is not landed yet.

Retained B at a7838ae922 was refused at B18990 after 4309 processed instructions (stack 336 B). BTF maps the 16-bit store to P0x38df, mov WORD PTR [rdi],ax. Its native address originates at P0x38bd, mov rax,[rsp+0x18]. Native incoming cell -240 has singleton map-value tag mask 64; at P0x38c2 RAX retains that tag while RBX is scalar. Specialize the agreed aligned allocated map-value reload to the existing saved-pointer arm, preserving its payload, raw read and native type. Mixed and missing proofs retain both arms.

Validation: 12 focused tests pass, including compiled differential checks of pointer payload and type. Adjusted B generation is running. Comparison, rounded frame check and first-load verdict are pending. No B has been loaded by this task yet.
Counts before -> current on landed source: named Tracee cohort 0/1 -> 0/1; recorded x86 census 299/385 -> 299/385. Other application counts remain as recorded; no census was run.

Background PIDs: pipeline 1242076; generation 1242080. Generation started 2026-12-07T06:27:29Z; expected generation finish about 06:30Z based on predecessor 132.8 seconds, then the single-load guest step. Output: /workspaces/kprog-raw/xlsframe129/gen and /workspaces/kprog-raw/xlsframe129/verdicts. Progress: /workspaces/kprog-raw/xlsframe129/pipeline-status.json.
Exact next step: the running pipeline checks the rounded chain <=512 B, compares against the retained a7838ae922 B with bsame.py, uses vindex claim, and loads only a changed unindexed B once. It indexes the verdict, summarizes with vlog.py, lands on an acceptance gain or saves/drops otherwise, removes compiler intermediates and commits the final receipt. Read /workspaces/kprog-raw/xlsframe129/finish.exit and the updated result.md; continue from the mapped first refusal if refused. Keep this B's recorded verdict.
Blockers: generation and checker outcome pending. No task session remains waiting.
