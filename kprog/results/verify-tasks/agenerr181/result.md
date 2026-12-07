Tracee post-xKDiTz: register-width native word lowering

Candidate commit 59b868bcbab0fbc37bf2cf6db3cacf1c4a252774 restores ec691a20b0 with prerequisite e7238adb8d on current master and retains recurrent native W-register subtraction in a single unsigned 32-bit value instead of two volatile halfword temporaries. The modulo-32 result and zero extension are unchanged. Ordered native accesses, exits, flags and the existing guarded interval identity are kept. Fourteen focused native semantic tests pass.

The completed predecessor capture ranks B41334/P0x3c8c (72 calls), B53448/P0x4b7c (72), and B40410/P0x3b70 (70). narrowing-evidence.json records the differing values beside agenerr179/narrowing-evidence.json and traces them to native operations. At P0x3c8c R8 carries the native copy index/next index and R9 carries the LDRB byte. R0 and fp-8 belong to the numeric iterator. The fp-192 byte summary differs between 00?????? and 0m??????. stack-writes.json maps 38 halfword stores at fp-186 to the high half of the native word and two byte stores to copy-result locals. The predecessor transfer processes 1813004/1813005 had already exited.

Pipeline state: complete; status: refused; worktree action result: 0. Rounded frame chain: 448 bytes. Comparison, claim, load identities and verdicts are retained in records.json and instruction-evidence.json. The verification source commit is 59b868bcbab0fbc37bf2cf6db3cacf1c4a252774.

/workspaces/kprog-raw/agenerr181/results/agenerr181-000/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz.log.gz	refused	B42283	BPF program is too large. Processed 16777217 insn	processed=16777217	stack=384+0

Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Other applications retain their counts; none generated or loaded.

Production status: candidate saved and worktree dropped, or remaining action recorded in pipeline-state.json.
NEXT: Read instruction-evidence.json and the indexed refusal. If this B reaches the processing limit, obtain its single permitted diagnostic capture and compare its heaviest heads with agenerr180; select the next native lowering change from those measurements. Do not repeat its ordinary load.
Background jobs: pipeline ended. Raw output: /workspaces/kprog-raw/agenerr181/.
Blockers: none.
