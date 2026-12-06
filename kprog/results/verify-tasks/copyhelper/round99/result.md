Copy/fill first verdict at a 512-byte frame, round 99

Both named requests generated successfully from 6708f936d1c0d36799a319982476182b193d862e, with matching clean source identities at generation start and end. The verification driver used that same commit. Both objects differ from their prior round98 objects under bsame.py and have .text = 0 bytes and kprobe/trusted = 512 bytes.

The round98 pipeline made one first load: post-fg2gAp B at 6708f936d1 was refused at the processing limit, after 16,777,217 processed instructions, with a 512-byte frame. The checker ended at B576105 (r4 &= 15728640). Its debug row begins at B576096 and maps to generated source line 14192, P 0x47f5: cmp QWORD PTR [rsp+0xa8],0x7. The source label, exact debug mapping, instruction bytes and checker excerpt are retained in instruction-evidence.json. This observation identifies the processing limit; it does not identify which earlier instructions account for the visited states.

post-vGBOlO reused the indexed refusal for the same executable object and load context. A comparison of both new B objects is same 140d207673227f5d4ad1e136d3fafaa0d1fc198700cb4a18f09ef05ec7df5430. Read-only index lookups confirm both verdicts under key c4cdafab239809bbb3952694661e9a513f1de9593c692d14e02a0b4e96bffed5. This session performed zero generations, zero claims and zero loads. Previous B verdicts stay recorded with their source commits.

No production change landed because neither named request gained acceptance. wt.sh drop copyhelper98 saved all seven candidate patches under /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper98-20261206T014259Z and removed the worktree at 2026-12-06T01:42:59Z:
0e42917607 Recover width-preserving frame storage candidate
5c1a90a9f3 End full-width helper output lifetimes at their definitions
d68a27eee5 Remove unreferenced private cells after scalar reconstruction
4f5908c5fb Preserve guarded qword copy intervals in x86 emission
8eadc982e6 Recognize signed immediate definitions in frame reconstruction
28f90dc46c Preserve the full unsigned low-word range in frame proofs
6708f936d1 Check the proven-cell set in unsigned storage unit cases

Counts before -> after, retained round98 basis with no new census: named x86 Tetragon 0/2 -> 0/2; copy/fill cohort 33/43 -> 33/43; x86 Tracee 7/8 -> 7/8; arm64 Tracee 26/31 -> 26/31; arm64 Tetragon 0/2 -> 0/2. Application counts outside these named requests are retained receipt counts.

Exact next step: obtain the single permitted processing-limit diagnostic for the retained post-fg2gAp B using /workspaces/kprog-raw/xlsframe13/diagnostic/run.sh and its state_log.c. Use /workspaces/kprog-raw/copyhelper98/u32/gen/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp/trusted_x86.bpf.o and its recorded context; record the diagnostic beside the existing refusal, without a new verdict claim or ordinary reload. Analyze the instruction visitation histogram and map its leading instructions to P before choosing a compiler change. The seven saved candidate commits remain available for restoration in a fresh authorized worktree when implementation begins.

Blocker: the generated B reaches the checker's processing limit. The assigned verdict-and-mapping step is complete. No background jobs from this task remain.

Cleanup: completed copyhelper98 compiler intermediates were removed from /var/tmp/kprog-tmp/copyhelper98. Scratch JSON, JSONL and logs were preserved under /workspaces/kprog-raw/copyhelper99/scratch-records before removal. cleanup.json records every file and byte count. Generated B, proof objects, checker logs, measurements and indexed verdicts remain on persistent storage. Raw evidence for this step is /workspaces/kprog-raw/copyhelper99/ and the retained pipeline outputs are /workspaces/kprog-raw/copyhelper98/u32/.
