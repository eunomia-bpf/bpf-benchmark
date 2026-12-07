post-LSEu4v retained first-load refusal attribution

The diagnostic step is complete under the task's measured-cause stopping condition. No production change was made or landed in this step. No generation, claim, or load was repeated. Candidate b936e3aadfc0fa77b3603485512552673d38bd26 remains unlanded with its recorded refusal.

Counts: named Tracee cohort 0/1 accepted before and 0/1 after. The recorded x86 census baseline remains 299/385; this step does not establish a new census or whole-application total.

Retained results:
- B at 0a0ee1c601c60eab8473a87a2455279bfa38a7cd: refused at B444593 after 21,580 processed instructions. The byte-store destination had a widened interval. Its prior instruction evidence is included unchanged in instruction-evidence.json.
- B at b936e3aadfc0fa77b3603485512552673d38bd26 (SHA256 f08e49c59b71b13c9e7e0b46a6f65a3cb21ea1a9007c67bb133a6a278ada0ef9): refused at B486613 after 1,057,677 processed instructions, stack depth and rounded chain 512 bytes. The instruction is r3 >>= 8. Immediately before it, B486612 copies R8 into R3, and both have event_data_map pointer type with value size 32536 and offset interval 0..27899. The checker reports R3 pointer arithmetic with >>= operator prohibited.

The BTF row at B486612 maps to generated source line 33268, __u64 __x86_count = (__x86_copy_result >> 8) & 4095ULL. Its nearest preceding native annotation is P0x76b2 (xor edx,edx). This is the location of the generated copy-result decoder, rather than a native shift instruction. The caller invokes X86_SIM_L_COPY_SCALAR8_INTO with bound 4095, source X86_RAX, and destination X86_RDI. The intended decoded count interval is 0..4095; the retained refusal concerns pointer type before count extraction. The evidence does not establish the earlier instruction where that type arose.

The retained object hash matches its source map. The earlier bsame comparison reported different bytecode from 0a0ee1c601, and the indexed first load recorded refused. The verification source identity names candidate b936e3aadf and shared driver commit 3b2d06adf08a9e35de431a2230c921772d4af818. This step uses those existing results. vlog.py on the complete retained log reports B486613, processed=1057677, stack=512; its status field is unknown because the capture lacks the normal wrapper trailer. The retained verdict JSON and durable index record refused. The shorter verdict log contains a partial state window; complete instruction evidence comes from diagnostic/full-state.log.gz.

Visits from the same retained load: P0x1654 region 348835 and P0x349a head 1276. Earlier B at 8804541b47 retains 16777217 processed, P0x1654 region 5302200 and P0x349a head 9670. Earlier B at 0a0ee1c601 retains P0x1654 region 8830 and P0x349a head 2.

Exact next step: in a new task worktree, trace the definition and merges of __x86_copy_result for the generated copy at nearest P0x76b2, including X86_SIM_L_COPY_SCALAR8_INTO and x86_sim_bpf_copy_bytes. Determine why the result decoder receives the destination pointer rather than a packed scalar. Preserve the native byte sequence, count interval, pointer types, fallback behavior, and rounded chain at most 512 bytes. Then make the source correction, generate only post-LSEu4v if still unaccepted, compare with its latest retained B using bsame.py, and load a different unclaimed B once under the shared index protocol. Do not reload the retained candidate.

Blocker to acceptance: measured pointer-typed copy result at B486613. No background job or task worktree remains. Raw evidence: /workspaces/kprog-raw/xlsframe121; original capture: /workspaces/kprog-raw/xlsframe119/diagnostic/full-state.log.gz. All original data remains in place.
