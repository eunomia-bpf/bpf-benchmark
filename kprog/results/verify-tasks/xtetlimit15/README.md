# Scalar OR32 zero flag

Application: x86 Tetragon; fourteen named requests in programs.tsv share the post-13aOPX B. Retained accepted counts before: 0/14. Retained accepted counts after: 0/14. Candidate status at receipt creation: pending. No census ran.

Candidate 4068970e29 restores saved 3bceb6ada3's fixed-width stack fills. Candidate 6843009e07 lowered general logic zero flags arithmetically. Its changed B was loaded once and indexed refused at B146 after 135 processed instructions, where pointer arithmetic requires a prior null refinement. The general-flag directory retains that verdict, source mapping and instruction evidence. Its object frame is 496 bytes; the checker reported 392 bytes reached at refusal.

Candidate 52fbac7de237a2e4b5797c191259e4c69eef4600 retains the original comparison representation for general logic conditions and lowers register OR at 32-bit width only. For its width-masked unsigned result v, the zero flag is ((v | -v) >> 63) ^ 1. A nonvolatile empty register output constraint keeps this arithmetic representation through lowering; unused flag computations can be eliminated. The register value and CF, ZF, SF, OF and PF values stay equal. This follows design.md step 2: specialize a faithful interpreter to P and give B to the stock checker. The measured block is P 0x22b4, or r8d,ecx, followed by setne dil at P 0x22b7.

The actual logic-flag macro plus the actual OR32-specific override match the original macro in 662,164 cases across 8-, 16-, 32- and 64-bit values, exhaustive 16-bit values, unsigned boundaries and full-width pseudorandom values. The harness compiles with clang-18 -O2 -Wall -Werror. A focused clang-18 BPF compilation emits no conditional branch for OR32's zero flag; condition-disassembly.txt records it. The final production change against restored 4068970e29 adds seven lines in the existing register ALU macro. Verification commit: c65d03ba6587a59916d4e33853e8757c12664b10.

Current result: No new indexed verdict yet.

Pipeline PID 134775, started 2026-12-05T19:19:04Z; estimated finish around 19:23Z if pending. Raw output is /workspaces/kprog-raw/xtetlimit15/. The driver compares with the most recent retained B under general-flag/gen, stops on same B or any claim other than newly reserved, and indexes each actual load result. Generation alone has a 6 GiB limit; guest loads run outside it. Source and candidate.patch are retained there. Exact continuation and worktree disposition are in result.md. No timing ran.
