Counted-copy shared cleanup candidate and retained diagnostic evidence

Named request: arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r.
Production candidate: 141536d2258ca6e536d6f09480e259a016813ba7 — Share counted byte-copy cleanup across native exits.
Restored on current master: c75f914d39 (ee2c0f6561), 93cdcdb9e4 (ccd43abd8a), 0053ba4b53 (99eb3f6ebe), d1ba3a4d63 (82312ab61b), 3fb1be4d0d (5d5d3d54a4).
Landing: unlanded; worktree: drop. Candidate verification source: 141536d2258ca6e536d6f09480e259a016813ba7.

The aframe233 collection completed before this session. Its collector and transfer server had exited. Relay aframe233-1 returned 0. The retained B/image/loader identity matches the diagnostic intent. The existing B at 5d5d3d54a4 keeps its indexed refusal: B11524 at native P0x4b3c, 16-bit load from X27+3466; processed 16777217; stack 464+40 B. No diagnostic or retained verdict load was repeated.

The diagnostic contains 497854 captured instruction visits at 14386 distinct indices; 112936 visits are in the sole copy helper. It is a retained rotating-log window, not counters covering every instruction in the full run. Absent indices have unknown full-run counts. These observations establish the busiest sites in that retained window only. Source groups: iterator line 57, 30210 visits; destination write line 66, 22709; helper entry line 47, 12502; result packing line 69, 11314; exit predicate line 67, 7758. B36004 and B36005 each have 3310 visits. B35986-35988 each have 2524 visits on iterator cleanup. instruction-evidence.json retains mappings and the other source groups.

The candidate carries the existing packed copy result through one common iterator cleanup for native byte/bound exits and bound exhaustion. It preserves read/fault-choice order, all destination writes, and both return modes. It adds no native runtime check or refusal. This follows design.md's faithful specialized interpreter sentence. The frozen-path opening cites the retained diagnostic. Focused differential checking passes 65536 cases over every bound 0..4095, address modes, fault choices and both exit modes; results, read counts, choice counts and every destination byte match. The final compiled frame remains to be measured by the new B's single stock-checker load.

Candidate status: refused. Comparison: different: rel .rel.text rel .relkprobe/trusted sec .text sec kprobe/trusted. Claim exit: 1.
Verdict summary: /workspaces/kprog-raw/aframe235/results/aframe235-000/arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r.log.gz	refused	B28937	BPF program is too large. Processed 16777217 insn	processed=16777217	stack=464+32.
Counts before -> after: named Tracee 0/1 -> 0/1; Tracee 139/169 -> 139/169; arm64 263/349 -> 263/349. Application totals inherit the supplied census plus the named landed gain; no census was run.

Exact next step: Read records.json and vlog.txt. Keep this B and its indexed verdict. Map the first refusal through BTF and the retained native proof before choosing another change; restore the saved chain only for that change. A claim-busy entry requires collection from its named owner.
PIDs: {'generate': '327940', 'server': '328515', 'finish': '329702'}. Raw output: /workspaces/kprog-raw/aframe235/. Generation normally takes 5-10 minutes; transfer and first load add 5-10 minutes. The finite driver has a 25-minute deadline from startup. Expected archive: /workspaces/kprog-raw/aframe235/aframe235-000-result.tar.gz. Relay: spark-relay/res/aframe235-1.out and .rc. Remote PID/log: /home/yunwei37/kprog-verify/aframe235/worker.pid and worker.log. The current Workspace pod address is 10.42.1.20 (hostname -I), transfer port 20235. Generation alone has the 6 GiB address-space limit; the 16 GiB guest runs outside it. The driver stops only this task's transfer server after verdict collection. No predecessor server remains.
Blocker: none.
