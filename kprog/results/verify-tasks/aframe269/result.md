aframe269: frontend cause measured; bounded stack-write candidate saved; no landing.

Commits saved in /workspaces/kprog-raw/worktrees-saved/kprog-aframe269-20261207T004951Z:
c46d70c02b Share scalar-store debug locations by source line (restores 9db92a735d).
273f097a63 Check emitted BTF line record preservation (restores f99dda5f1d).
8b7c48f41e Retain native boundary labels without frontend temporary names (restores b11e9875bc).
9e6c1accb4 Bound frontend expansion of stack write events.

New candidate relative to restored source: production +15/-5, fixture +88, freeze evidence +2. Design specialization step 2. One owned-write macro expansion schedules the primary write and up to eight discarded-byte writes. The existing owned-write implementation and all type definitions remain as they were.

Whole parsing: statement nodes 117323787 -> 106746113; statement storage 3596755456 -> 3273102624 bytes; peak RSS 5134608 -> 4736796 KiB. The frontend retains its large AST while constructing IR, before region partitioning starts.

Source 51575 is PC 0x3a10, str xzr, [sp, #72]. Focused expansion 114540 -> 84598 bytes; added IR instructions 5691 -> 3642; result-defining instructions 3151 -> 1941; allocas 415 -> 245. 540672 write schedules match at O0 and again at O2, including operand and tag evaluation and unspecified-value read order. Fixture B compares same with bsame.py; 28 composite debug types and 1868 bytes of BTF line records remain.

Fresh post-5VMIVk at 8b7c48f41e: generation error after 105.0 s under 6291456 KiB; frontend allocation at source 51614:24012 (PC 0x3a1c, ldr x2, [x2]). Fresh at 9e6c1accb4: generation error after 102.7 s under the same bound; frontend allocation at source 77816:85 (PC 0x5a0c, ldrh w8, [x29, #3466]). That next load adds 2576 IR instructions, 1339 result-defining instructions and 128 allocas in its fixture.

No full request B, full-request bsame comparison, call-chain measurement, claim, guest load or new checker verdict. The other 19 named requests were not generated. Current exact-request index scan: zero records for the cohort. Prior verdicts stay with their B and source commits.

Inherited application counts before -> after, without a census refresh: bcc 23/23 -> 23/23; cilium 28/28 -> 28/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; tracee 140/169 -> 140/169; total 264/349 -> 264/349.

Exact next step: Restore 9e6c1accb4 in a fresh task worktree. Move region partitioning before the macro expansion of the known-nonstack load at source 77816, or emit that load's statically selected branch in bounded C while keeping pointer types, interval semantics, BTF types and source lines. Generate post-5VMIVk within 6291456 KiB. After a complete B exists, measure rounded call chains (<=512 B), compare retained B, claim and load a reserved changed B once in a 16 GiB guest, record its verdict, and land on a named gain; then continue the other 19 requests.

All jobs finished, no background PIDs remain. Worktree saved and removed. Blocker: full frontend IR generation still exceeds 6 GiB before region partitioning. Receipt: kprog/results/verify-tasks/aframe269/README.md. Raw diagnostics and scripts: /workspaces/kprog-raw/aframe269/.
