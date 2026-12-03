# Arm64 miscellaneous refusal requests

Run: amisc, started 2026-12-03 19:54 UTC. These are eight named requests from census 20261203T155038Z. Production change 04df6cce8d preserves P's existing packet-length guard when data was loaded before the length snapshot.

| Application | Request | Census | Current retained verdict | Processed instructions |
|---|---|---|---|---:|
| Cilium | post-nYtus7 | refused | accepted | 29636 |
| OTel | post-BxGDlf | refused | accepted | 25851 |
| Tetragon | post-EeZd6b | refused | accepted | 3538928 |
| Tetragon | post-5sOQk2 | refused | refused B5078: map-value pointer plus 4294967168 | 6830 |
| Tetragon | post-Z9ztjU | refused | refused B4026: map-value pointer plus 4294967168 | 2158 |
| Tracee | post-Xpuai5 | refused | refused B95: access beyond struct | 85 |
| Tracee | post-l4q9XW | refused | refused B95: access beyond struct | 85 |
| Tracee | post-H1lcV9 | refused | refused B17845: analysis instruction limit | 16777217 |

Named-request accepted counts: Cilium 0/1 to 1/1; OTel 0/1 to 1/1; Tetragon 0/3 to 1/3; Tracee 0/3 to 0/3. The coordinator's census owns full application counts.

Raw artifacts: /workspaces/kprog-raw/amisc/{before.json,comparison.json,vlog.tsv,candidate-vlog.tsv,round2-comparison.json,round2-first-vlog.tsv}. Requests and generated object locations are retained there. The accepted Cilium object is candidate-gen; the accepted OTel and Tetragon objects are gen. Round2 generation reproduced those accepted objects with bsame.py and inherited their verdicts.

The current Tracee post-H1lcV9 refusal maps to P 0x11a8, bl memset, recorded in post-H1lcV9-round2-source.txt. Round3 generation and comparisons continue the existing map-fill shaping candidate.
