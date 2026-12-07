# xframe196: saved POP tag conversion

The first load of post-0s9h2j B generated at ccfbedf228 was refused at B594/P0x125 after 64,848 processed instructions, with frame 488+0 and rounded chain 512. This task read and summarized that existing verdict; it issued zero new claims or loads of that B. The refusal is an indexed 32-bit native load whose map-value offset has no minimum interval bound. Instruction evidence and logged loop-target counts are in instruction-evidence.json.

Candidate e36255f5b7 keeps saved pointer tags and saved scalars in separate assignment arms with unchanged cell bits and raw-read selection. Fourteen focused tests pass, including all 256 byte tags. The candidate includes preceding unlanded fill/frame changes. The design sentence is: 逐指令 handler 内部的内存访问走普通 BPF 指针类型。verifier 用它现有的规则检查它们。

Named counts remain Tetragon 0/33 and Tracee 0/19. The candidate generation and conditional first-load pipeline runs under /workspaces/kprog-raw/xframe196, PID 1664565, generation PID 1664567. It compares against the ccfbedf228 object, keeps identical verdicts, records chains above 512 without loading, and follows indexed claims for a changed B. Generation alone has the 6 GiB limit. Expected finish is around 15:05Z on 2026-12-07.

The completed xframe195 worktree was saved/dropped through wt.sh; its raw logs remain. Completed predecessor compiler scratch was removed. The xframe196 worktree stays for the running pipeline, with TTL 17:43:35Z. result.md names the exact continuation.
