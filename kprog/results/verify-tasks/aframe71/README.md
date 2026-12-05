# aframe71: arm64 Tracee post-TNNfTY

One changed B from source 396aaf988b5d706658e9a5c4d6a210b0f9a80bf4 was compared with the retained aframe69 B, claimed, and submitted once on Spark1. The comparison was different. The standard checker refused it after processing 16,777,217 instructions (limit 16,777,216), ending at B14529. It recorded 655,576 total states, 11,615 peak states and 152 maximum states per instruction. The earlier B at 5f6bf7cb65573d200fc58209a0a970082688bd58 retains its own processing-limit refusal.

The object has one helper in .text. Main uses 448 bytes and its sole callee uses 32 bytes. Both are already multiples of 32 bytes: the complete call-chain bound is 480 bytes. The load reached the standard checker through the existing loader. Its report says stack depth 448+0 on the examined path. Static call-chain analysis includes the helper even when that path has not called it.

Tracee named cohort: before 0 accepted / 1 refused; after 0 accepted / 1 refused. Application-wide counts were not refreshed. Generation ran earlier in aframe70 and completed with status 0. This session performed one changed-B load and added its actual refusal to the shared verdict index under the existing aframe70 claim.

Verification sources: c65d03ba6587a59916d4e33853e8757c12664b10. Spark identity and kernel image digest are retained in spark-identity.json. frames.json, refusal.json, verdict.json, evidence.json, batch-003-manifest.json and checker.log.gz preserve the result and its identities. Raw batch output is /workspaces/kprog-raw/aframe71/load-results; disassembly is /workspaces/kprog-raw/aframe71/candidate-disassembly.txt.

No production change landed. The three existing aframe70 commits are saved at /workspaces/kprog-raw/worktrees-saved/kprog-aframe70-20261205T100723Z. The task worktree was dropped after saving its commits. Spark driver 1595526 completed batch-003, wrote driver.rc=0, and shut down guest process 1595528; no background job remains for this step. The design contract remains the faithful ISA interpreter specialized to P with ordinary stock abstract interpretation, kprog/docs/design.md lines 770-779.
