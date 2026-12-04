# Tracee displaced context access

Named Tracee cohort: 0 accepted / 5 refused before, and 0 accepted / 5 refused after the candidate; 0 generation errors. These are the five requests in `programs.tsv`, rather than an application-wide census.

The native entry at offset `0x11` copies RDI into R12. At `0x2cf7`, `lea rbx,[r12+0x50]` forms the entry-context address plus 80. At `0x2d01`, `mov ecx,DWORD PTR [rbx]` reads bytes 80 through 83. All five native objects have these instructions. `context-access-evidence.json` retains the disassembly spans and entry assignment. The earlier 8-byte read at `0x146a` is a separate instruction.

B generated from landed source `0a8a2de82dd8a611dbafece6fdddde0a53c17592` is refused at B193735: opcode 0x61, source R2, displacement 0, width 4, with R2 typed as context plus 80. The log records the address addition at B193700 and its stack spill at B193701. This first refusal represents a 4-byte P access through an already displaced native register. `baseline-instructions.json` records the B instruction bytes around that refusal.

Candidate `696eb2464f` preserves a separate base operand inside `X86_SIM_L_CTX_FIXED_LOAD`. The change has 6 added and 4 removed production lines, with no test lines. This prevents commoning inside an individual typed read, but the input register already carries the displacement created by P's LEA. Each of its five B objects is different under the object comparison, received a claim, and was loaded exactly once. Each is refused at B206559, a 4-byte read at R1 plus 0 with R1 typed as context plus 80; processed 12619 instructions, stack 464 B. The five native-object hashes equal their retained predecessor hashes. Each verdict was added to the shared index. `programs.tsv` records both source identities and all log paths.

The candidate was saved and its worktree removed. No production change was landed. Saved candidate: `/workspaces/kprog-raw/worktrees-saved/kprog-xctxtr-20261204T063340Z`. Raw output: `/workspaces/kprog-raw/xctxtr/`. `verification-identity.json` records the verification-source identity and loader/kernel hashes.

The completed step records the common cause and evaluates one candidate against all five named requests. The next production step is to preserve an affine entry-base relation across decoded LEA and MOV_LOAD instructions, including joins and register writes, so B reads the same bytes through the original context base plus displacement. Genuine semantic refusals retain their verdicts.
