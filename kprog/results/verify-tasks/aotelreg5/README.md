# Current master accepts post-4PVpCs

One newly generated arm64 B for post-4PVpCs was loaded once on Spark1 in a dedicated KVM guest. Source commit: 34bbd9c13e4ac45d430907e61fc4ac330d80118b, with an empty production diff. Verification-tool commit: 7af777daa2130dff6b77289e410a0e3e1cdbb473. The stock verifier accepted it after 5,679 processed instructions; stack depth was 304. The request returned rc 0, and the guest and verification script exited 0.

| Application / request set | Retained before | This step |
| --- | --- | --- |
| OTel / post-4PVpCs | refused in aotelreg3, 0/1; accepted by the unlanded aotelreg4 combination, 1/1 | current master accepted, 1/1 |
| OTel / post-BxGDlf, post-J5lN5l, post-NVpahW, post-Zr7Phr, post-drFfWH | accepted, 5/5 | zero new loads |
| Cilium / post-5OzNAT | accepted, 1/1 after c14f4a5747 | zero new loads |

The retained application counts are OTel 5/6 and Cilium 11/27. This step supplies one current-master OTel acceptance. Application-wide counts are supplied by the coordinator's census. The old refusal and the combination candidate retain their own source identities and numbers.

Current master includes e2acbd78ac, which gives the arm64 byte-copy routine static linkage, and retains c14f4a5747's stack-address form. The task's first check succeeded with this source. Production changes: zero. The saved stack-address change was not applied.

The first view used coordinator/tools/vlog.py. It labeled the accepted log refused because the libbpf diagnostic "elf: skipping unrecognized data section(6) .native_lab.rodata" was treated as a refusal wrapper. The per-request JSON records accepted with rc 0; the verifier log records successful processed-instruction and stack-depth summaries. There is no refusing instruction.

Three preparatory generation attempts stopped at sparse-worktree dependencies: the trusted wire header, the native loader source, and the formal header include tree. Those tracked dependency directories were added to the sparse checkout, and generation then completed in 82.5 seconds. All attempts are retained under /workspaces/kprog-raw/aotelreg5/. Kernel and verify-b hashes on Spark matched the producer identities. The guest used kernel 7.0.0-rc2+.

Evidence: evidence.tar.gz contains newly generated B and proof objects, generation identities and attempts, request row, returned logs and verdict, kernel/loader identities, and the transfer/load scripts. identity.json and summary.json provide directly readable records. Raw directory: /workspaces/kprog-raw/aotelreg5/.

Next: use this request's B identity and verdict in the coordinator's master census. Continue other problem tasks without applying the aotelreg4 stack-address hunk for post-4PVpCs. Start from summary.json, identity.json, and baseline-gen/ in the raw directory. No remaining blocker.
