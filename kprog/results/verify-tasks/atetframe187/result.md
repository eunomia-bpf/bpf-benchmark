# Paired stack-restore capture recovery

Request post-JJoagQ (Tetragon) at saved source 8fbcedb05c57564f4429ced59f1fa094930704cd remains refused at B116558 / P0x1918 after 16,777,217 processed instructions, frame 416 bytes. The retained verdict was summarized with vlog.py; its verification source is c65d03ba6587a59916d4e33853e8757c12664b10. The previous diagnostic used the same retained B once on spark1. This task performs zero generation, zero indexed loads, and zero diagnostic loads.

Scoped acceptance counts: Tetragon 0/1 before and 0/1 after; BCC, Cilium, Katran, OTel and Tracee each 0/0 before and after. Application totals belong to the coordinator census.

The lab reboot ended the previous upload endpoint. Relay request atetframe187-1.sh recovers only the existing Spark archive from /home/yunwei37/kprog-verify/atetframe186. The workspace endpoint is 10.42.1.20:48601. Existing zero-length upload evidence under atetframe186 is preserved. The restored task worktree was saved and dropped without a production commit at /workspaces/kprog-raw/worktrees-saved/kprog-atetframe187-20261206T154158Z.

Recovered diagnostic: 793815 captured instruction visits, 3343 distinct instructions; 384376 visits mapped to P0x1918-P0x1924.
B116505 / P0x1918: 405 visits, 116505: (05) goto pc+34; differing fields: none in sampled states. Source and sampled values are retained in analysis-summary.json and histogram.json.
B116540 / P0x1918: 405 visits, 116540: (79) r1 = *(u64 *)(r10 -216); differing fields: none in sampled states. Source and sampled values are retained in analysis-summary.json and histogram.json.
B116541 / P0x1918: 405 visits, 116541: (16) if w0 == 0xb goto pc+6; differing fields: none in sampled states. Source and sampled values are retained in analysis-summary.json and histogram.json.
B116542 / P0x1918: 405 visits, 116542: (26) if w0 > 0x9 goto pc+21; differing fields: none in sampled states. Source and sampled values are retained in analysis-summary.json and histogram.json.
B116543 / P0x1918: 405 visits, 116543: (b4) w2 = 1; differing fields: none in sampled states. Source and sampled values are retained in analysis-summary.json and histogram.json.
B116544 / P0x1918: 405 visits, 116544: (6c) w2 <<= w0; differing fields: none in sampled states. Source and sampled values are retained in analysis-summary.json and histogram.json.
B116545 / P0x1918: 405 visits, 116545: (54) w2 &= 622; differing fields: none in sampled states. Source and sampled values are retained in analysis-summary.json and histogram.json.
B116546 / P0x1918: 405 visits, 116546: (56) if w2 != 0x0 goto pc+1; differing fields: none in sampled states. Source and sampled values are retained in analysis-summary.json and histogram.json.

Exact next step: use analysis-summary.json and histogram.json to make the measured source-preserving paired-restore lowering change in a fresh task worktree, restoring source 8fbcedb05c57564f4429ced59f1fa094930704cd. Preserve value, metadata, payload and independent environment-read order, and a frame at most 512 bytes. Generate post-JJoagQ, compare its B with the retained B using bsame.py, then claim and load only a changed reserved B once. Land on named-request gain, then process the other fourteen Tetragon requests lacking retained acceptance. The existing diagnostic and indexed verdict are never repeated.

No production change landed. Capture recovery and instruction analysis are complete.
