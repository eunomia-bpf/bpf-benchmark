# Cilium finite packet-offset diagnosis

This step diagnoses post-3K6LOf and post-lPt6tY from the 20261203T1140Z census. Both retained stock-checker verdicts are refused at B2183, `R2 offset is outside of the packet`, after 7308 processed instructions and stack depth 408. One-line summaries were read before the adjacent register/branch evidence. Production changes: 0 lines. New generation: 0. New loads: 0. Each retained verdict is kept.

The retained B generation source is 10bc606d7d8e499568df55f2004dc3906a2ffda0; the load utility commit is c6db3ef927932077af2c9cbe7b9507c483d222f9. source-commit.txt names master observed during diagnosis. records.jsonl preserves both original P paths, original/proof/B hashes, the generation records and load-log paths. No current-master census was run.

## Instruction evidence

For each request, the original input object has `movl 0x1a(%r12,%rax,4), %eax` at tc/tail address 0x632c in tail_handle_ipv4_cont. Its entry is 0x5690, so the input function-relative offset is 0xc9c. The retained proof P expresses the same instruction at 0xca0; its preceding instructions are at 0xc88 (testb), 0xc8d (sete al), 0xc90 (cmpb), 0xc98 (setne cl), 0xc9b (orb al,cl), and 0xc9d (movzbl cl,eax). The original input has corresponding addresses 0x6314, 0x6319, 0x631c, 0x6324, 0x6327 and 0x6329. The separate address spaces are preserved in the two P excerpts. Original retained generated C also names x86_l_ca0 and the indexed load.

Both setcc results are boolean. Their OR, zero extension, and scale therefore select exactly offset 26 or 30. The load reads four bytes: the greatest accessed end is 30+4=34. P's entry compares its packet head length to 34 at 0x56b5 and branches at 0x56b8 before loading its packet base at 0x56ca.

B135 preserves the length condition; B136-B138 establish data+34 <= data_end. The checked base is saved at fp-280 and retains pkt(r=34). At B2176-B2179 the boolean choice becomes scalar {0,4}. B2180 restores pkt(r=34), B2181 adds that scalar and changes it to pkt(id=124,r=0), and B2182 adds 26. B2183 performs the four-byte read and is refused. The B excerpt ties the address calculation to generated-source line 2435 and the read to x86_mem_access.h:50.

This refusal is a B-side range-expression problem. The refusing path has an existing 34-byte range and a finite offset bounded by that range. It does not establish a P-side out-of-bounds access. The stock checker correctly declines the variable-derived packet pointer carrying r=0.

## Counts and continuation

The named pair stays 0/2 accepted. counts.tsv carries the 1140Z census plus the predecessor xmisc loader-verdict overlay: bcc 24/25, cilium 57/64, katran 1/1, otel 12/14, tetragon 50/116, tracee 39/167, total 183/387. Before and after are equal; concurrent master work is outside this snapshot.

Next: implement the finite boolean-offset representation in the shared ranges/provenance shaping stage so each existing choice has a fixed packet offset and executes the original single selected load. Start from kprog/verifier_shaping.py and kprog/x86/packet_bounds_ir.cpp, memory_access_typing/reuse_packet_data_values and the shared shaping invocation. Use a new task worktree, generate the two requests with its gen.py, compare each new B to the retained object with bsame.py, and load each changed B once. Keep both request verdicts and land only with gains and no accepted request lost. The jump-sequence pair and remaining groups follow afterward. No operational blocker was encountered. This session ends after the completed diagnosis step.
