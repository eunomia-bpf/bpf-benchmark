Tracee post-xKDiTz: tag-correlation candidate verdict

Candidate B at 4677df2bddb44b521aff41723d21b6a4504c06e2 was refused at B30786 / P0x4c6c (ldr x8, [x10]) after 29,759 processed instructions. The first refusal is R1 invalid memory access through a scalar. Checker stack depth is 312+0 bytes; direct object frame offsets are 312 bytes in kprobe/trusted and zero in .text. The earlier B at 2f0e5a30ad2fb83aa537c8c01efcf5187c21189e remains refused at B28404 / P0x4f08 after 5,051,255 processed instructions, with checker stack depth 304+0 bytes.

Generation completed in 291.316 seconds with peak RSS 5,054,792 KiB and exit status 0. The executable-section comparison reported different content. The verdict index reserved this candidate once, and one 16 GiB Spark guest load produced the recorded refusal. The result archive identity matched the input archive, kernel image, checker binary and returned files. The verdict was durably added to the shared index and its claim released. The generation and verification source commit is 4677df2bddb44b521aff41723d21b6a4504c06e2. Generation and load outputs remain under /workspaces/kprog-raw/agenerr152/; this receipt includes the returned archive and instruction evidence.

Measured cause: B30774 restores a tag from fp-28, and B30775-30777 tests (1U << tag) & 44. B30785 separately restores R1 from fp-96 as a negative scalar; B30786 reads through R1. Generated C line 63036 maps to P0x4c6c. Native context includes P0x4c10 (mov x10, x14) and P0x4c68 (tbz x10, #0x3f, 0x4c84). These observations locate the payload/tag provenance problem. They do not establish a source pointer type for the refused path, so the refusal is retained without changing the memory operation.

Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Application-wide totals remain with the coordinator census. No retained acceptance was regenerated or loaded. No new production change was made or landed in this session.

The unlanded prerequisite candidate was saved and its worktree removed by wt.sh drop agenerr152. Saved patches: /workspaces/kprog-raw/worktrees-saved/kprog-agenerr152-20261207T070052Z/. The empty agenerr153 worktree was also saved and removed. Local transfer server PID 1266608 was stopped after the uploaded result was collected. No background job remains for this step.

NEXT: trace x14's payload and tag before P0x4c10, including the values lowered into fp-96 and fp-28. Establish the source pointer provenance and identify where the lowering separates it from the tag. Restore the saved candidate chain in a fresh task worktree and change that lowering only when the source type is established; keep the native memory semantics and the existing frame limit. Generate post-xKDiTz only, compare against retained B, and submit one first load only for a different, newly reserved B.

Blocker to landing: the named request remains refused. This step ends with its measured instruction evidence recorded.
