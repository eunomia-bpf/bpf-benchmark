Copy/fill frame storage, round 98

Restored the four-commit candidate chain in the authorized copyhelper98 worktree. Both restored requests regenerated with clean matching source identities and compare same against their retained round96 B objects. Their 520-byte frames and indexed refusals remain recorded; neither B was loaded.

The selected tag-word variant maps the first refusal B475427 to P 0x4583. B475426 defines zero with MOV_ri, and B475427 stores it to private cell 344 at frame offset -520. Its next first read is in machine block 195107. The three reaching definitions carry zero, a block input, and a load from cell 278. The lifetime trace visited 938 forward states. Replacing that read by zero would change its value on other paths. Exact definitions, bytecode instructions and executable comparisons are in instruction-evidence.json and /workspaces/kprog-raw/copyhelper98/.

Candidate 8eadc982e6 recognizes MOV_ri in the existing 64-bit constant reconstruction proofs. Both full generations produced the same executable B as round96 and reused the recorded refusals through bsame.py, with zero loads. A diagnostic post-reuse constant pass reconstructed 112 reads and reused 226 cells; its frame remained 520 bytes. Alternative coloring and helper-output lifetime splitting also retained their measured storage totals.

B475428 materializes 4294967293 with LD_imm64, whose upper 32 bits are zero. Candidate 28f90dc46c admits the full unsigned low-word range for LD_imm64 in the existing storage proof and keeps MOV_ri's signed-immediate range. Candidate 6708f936d1 corrects the unit fixture's use of the returned proven-cell set. Ten constant-definition cases and nine upper-half boundary cases pass. The diagnostic reconstruction of the retained selected MIR with this allocator narrows 25 regions against 23 before and measures .text = 0 bytes, kprobe/trusted = 512 bytes, an 8-byte reduction. This diagnostic object received no load.

Production and verification source for the active full generation: 6708f936d1. Pipeline PID 235590 runs /workspaces/kprog-raw/copyhelper98/u32/pipeline.sh, with generation logs and exit files under /workspaces/kprog-raw/copyhelper98/u32/. Expected finish is about 2026-12-06T01:40Z. It generates both named requests, compares with their latest retained executable objects, claims changed B through vindex, loads only newly reserved B once, and indexes each actual verdict. The 6 GB limit encloses generation only. No fresh full-generation verdict has been recorded at this checkpoint.

Counts before -> after, retained round97 basis with no new census: named x86 Tetragon 0/2 -> 0/2; copy/fill cohort 33/43 -> 33/43; x86 Tracee 7/8 -> 7/8; arm64 Tracee 26/31 -> 26/31; arm64 Tetragon 0/2 -> 0/2. The new source's acceptance counts await its indexed results.

Unlanded commits in the task worktree:
0e42917607 Recover width-preserving frame storage candidate
5c1a90a9f3 End full-width helper output lifetimes at their definitions
d68a27eee5 Remove unreferenced private cells after scalar reconstruction
4f5908c5fb Preserve guarded qword copy intervals in x86 emission
8eadc982e6 Recognize signed immediate definitions in frame reconstruction
28f90dc46c Preserve the full unsigned low-word range in frame proofs
6708f936d1 Check the proven-cell set in unsigned storage unit cases

Exact next step: once the pipeline output exists, inspect generation.exit, load-0.exit, load-1.exit and u32/loads/*.results.json or load-decisions-*.json. Summarize any fresh checker log with coordinator/tools/vlog.py. If a named request gains acceptance, land with bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh land copyhelper98 and commit the final verdict receipt. On refusal, map its new first instruction to P, retain every indexed verdict, save and drop the worktree with wt.sh drop copyhelper98, and record that measured next step. Preserve raw logs and remove completed compiler intermediates after the pipeline ends. The worktree was created at 2026-12-06T01:11:56Z and must be landed or dropped before 04:11:56Z.

Blocker at this checkpoint: only the running full generation and first-verdict pipeline remains. No change has landed. The session ends under the shared no-waiting rule; the worktree remains available for the running pipeline and its immediate continuation.
