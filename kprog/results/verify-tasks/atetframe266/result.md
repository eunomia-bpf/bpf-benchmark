atetframe266: return-dependency candidate verdict and measured cause complete.

Production candidate 03a45308ce9f638fd74abfca0499d30be3d45641 — Retain saved arm64 return dependencies in local frame storage (unlanded, saved and worktree removed).
Candidate B refused at B18562/P0x1900 after 16,777,217 processed; frame 384 B. Earlier B at 50d248947f remains refused at B47011/P0x2980 after 10,010,225 processed; frame 408 B.

First refusal is in helper stack-release expansion. B18562 reads a fresh unspecified 64-bit scalar; adjacent byte stores retain 0..255. Native helper inputs are string_maps_8 and SP+12. X30 return set remains {0x948,0xaac,0xb2c}. Evidence includes candidate BTF/native-proof mapping and the retained log's state counts.
Named counts before -> after: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel, Tracee each 0/0 -> 0/0.
Predecessor bsame: different; single changed-B load and indexed refusal reused. This task generations/claims/loads: 0/0/0. Verify commit c65d03ba6587a59916d4e33853e8757c12664b10.

Receipt: kprog/results/verify-tasks/atetframe266/README.md and instruction-evidence.json.
Raw: /workspaces/kprog-raw/atetframe266/; original logs /workspaces/kprog-raw/atetframe264/results/atetframe264-001/.
Exact next step: restore 03a45308ce in one task worktree; derive SP interval at P0x1900/P0x190c and specialize existing helper stack-release expansion while preserving independent ordered environment reads, scalar/byte domains, return targets/default and frame <=512 B. Generate only post-JJoagQ, bsame against atetframe264 B, and claim/load a changed B once. Land only after the named gain.
No running jobs or external blockers. Step ends with measured cause recorded; no new production worktree was needed.
