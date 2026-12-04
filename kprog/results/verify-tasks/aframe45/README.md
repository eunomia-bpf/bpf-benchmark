# post-TNNfTY arm64 fill continuation

Named Tracee requests: 0/1 accepted before, 0/1 accepted after. This session covers post-TNNfTY only; Tetragon has zero requests generated or loaded. Application-wide totals remain with the coordinator census.

B at 29f87edfb9c5c89677d4d8bd0e48cee0d67ecda9 refused at B19465, auxiliary stack store -520, 5859 processed instructions, recorded stack depth 512. B at fad70972e389515416b991dd32b18e8c2803cb76 refused at B19574, auxiliary stack store -520, 5861 processed instructions, recorded stack depth 512. Both map near native P0x1128. programs.tsv, records.json and instruction-evidence.txt retain the exact objects and logs. Each changed B was compared with its most recent retained predecessor using bsame.py, claimed, loaded once and durably indexed. The original native proof object is byte-identical across these B and the retained 3dc7603ddd proof object.

Candidate fad70972e389515416b991dd32b18e8c2803cb76 groups the existing bounded fill numeric iterator into complete 64-byte blocks, followed by exact remaining words and bytes. It changes one production header, 9 added / 3 removed lines, following design.md step 2: compile-time specialization of faithful interpreter I to P. The extended differential check passed 289344 cases, including maxima 256, 368, 4095 and 4096; the earlier check passed 138208 cases. No production test or configuration files changed.

The candidate gained no named acceptance and was saved at /workspaces/kprog-raw/worktrees-saved/kprog-aframe45-20261204T094856Z; the worktree was dropped. candidate.patch preserves the production change. No production change landed. The current master auxiliary-frame refusal precedes the retained 79827fcf31 and 3dc7603ddd processing-limit sites. A P-side semantic cause was not established.

Batch-002 transfer initially reached the queue before copying completed. The driver exited while unpacking, before invoking the second load. Restoring the complete transfer and restarting with completed.json preserved batch-001 and performed batch-002 once. Future queue transfers should copy to a temporary filename and rename after completion. The task guest shut down and both generation processes ended.

verification-identity.json records the kprog/verify source commit, guest script hash and actual verify-b binary hash; spark-identity.json records the guest kernel image identity. Raw artifacts remain at /workspaces/kprog-raw/aframe45/.
