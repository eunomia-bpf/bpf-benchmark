# Arm64 miscellaneous request results

Run amisc, 2026-12-03. The production change preserves P's preloaded packet-data register at its existing entry head-length branch. The change follows design.md step 2: specialize the faithful interpreter to P and submit its eBPF representation to the standard checker. The production diff is 2 additions and 1 deletion in kprog/verifier_shaping.py, originally committed as 04df6cce8d.

| Application | Request | Fresh original-master B | Final B verdict | Refusing B index / processed instructions |
|---|---|---|---|---|
| Cilium | post-nYtus7 | refused | accepted | accepted / 29636 |
| OTel | post-BxGDlf | accepted | accepted | accepted / 25851 |
| Tetragon | post-EeZd6b | accepted | accepted | accepted / 3538928 |
| Tetragon | post-5sOQk2 | refused | refused | B5078 / 6830 |
| Tetragon | post-Z9ztjU | refused | refused | B4026 / 2158 |
| Tracee | post-Xpuai5 | refused | refused | B95 / 85 |
| Tracee | post-l4q9XW | refused | refused | B95 / 85 |
| Tracee | post-H1lcV9 | refused | refused | B39919 / 16777217 |

Named-request accepted counts, fresh original-master generation to final: Cilium 0/1 to 1/1; OTel 1/1 to 1/1; Tetragon 1/3 to 1/3; Tracee 0/3 to 0/3; total 2/8 to 3/8. Before this task, the most recent retained verdicts already accepted post-nYtus7, post-BxGDlf and post-EeZd6b: that retained baseline stays 3/8. The older 20261203T155038Z census in before.json recorded 0/8. Application-wide counts belong to the coordinator's census.

Final generation uses source c785b0149e with a clean production diff. final-comparison.json records all eight executable comparisons. Each final B matches a retained B that already has a first checker verdict. The three abandoned loop candidates differ from the final source; for those requests final comparison also matches the earlier retained B and reuses its recorded verdict. Final generation causes zero additional loads. programs.json names each native input, generated B, generation identity, matching retained B, first-verdict log and hashes. The verification utility commit used for loads is 2bd897813666ac8b475ef08c9d874681cc8c03e8; the loader binary hash is recorded separately. Raw files are under /workspaces/kprog-raw/amisc/.

Cilium's original-master refusal B146 corresponds to P 0x5c, ldrh w28,[x8,#12]. P had already loaded data before its 0x48 head-length branch. The existing range pass recognized that situation on joined paths; the change also preserves it at entry. The accepted candidate and final B compare equal. The focused matcher check passed four cases and 162 branch equivalences (guard-check.json).

Both Tracee skb requests are classified as frozen-P field-width refusals. P 0x28 is ldr x0,[x0,#168], an eight-byte load; B95 performs the same eight-byte load. The recorded arm64 BTF places the physical sk_buff mark/reserved_tailroom union at 168 with size 4, and physical sk_buff.sk at 24 with size 8. Public __sk_buff.sk is instead at 168/8. The existing entry contract uses the physical kernel skb. These instructions and layout identities establish the refusal without changing P or the checker. This agrees with the x86 request classification in 1b86658a79.

The Tetragon refusals remain unresolved. B5078 for post-5sOQk2 maps to P 0xaf8, adds x2,x23,x19; B4026 for post-Z9ztjU maps to P 0x7c8, adds x2,x23,x25. Both checker states contain a map-value pointer and offset 4294967168. Earlier native load/sub/store instruction windows are retained as observations; they do not by themselves establish a P-side cause. The next step traces the offset and flags through those branches and compares the pointer derivation in P and B.

The deferred loop candidate for post-H1lcV9 preserves its refusal at 16777217 processed instructions. The scalar-copy candidate stopped at B17845, P 0x11a8 bl memset; the map-fill candidate stops at B42707, P 0x2a20 strb w16,[x8,x11] in the inline copy loop. All three different map-fill candidate objects received one checker verdict; the two preliminary service-path errors did not enter the checker. round3-first-vlog.tsv records their first checker loads. The candidate gains no accepted request and remains in /workspaces/kprog-raw/amisc/deferred-loop-shaping.patch (also archived in deferred-loop-shaping.patch.gz), outside the production change. Every run keeps its own verdict and raw artifacts.

The next step is a separate task for post-H1lcV9's inline byte-copy loop at P 0x2a0c-0x2a28, starting from instruction-windows/post-H1lcV9-round3-source.txt, its refusal window, /workspaces/kprog-raw/amisc/deferred-loop-shaping.patch, kprog/formal/c/VerifierLoopShaping.h and kprog/arm64/arm64_sim_local_bpf.h. The Tetragon range/flag trace is the other remaining problem. Five named requests remain refused, of which two are recorded P-side. No timing run was performed.
