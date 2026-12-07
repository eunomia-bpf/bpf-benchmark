# Immutable arm64 helper captures

aframe291: immutable helper table fields captured by value; backend emission in progress. No new checker verdict and no named gain. Candidates saved; task worktree removed.

Commits:
- c96183ea7a Pass immutable private table cells by value across arm64 regions (unlanded production, fixture and freeze records).
- Restored 14 preceding candidates through 6f35dc63d2; all 15 current candidate hashes are in candidate-commits.tsv.

At arm64_l_27f8 / source line 35606, the helper only reads all 14 captured pointer cells of the 760-byte table. Table offsets 576/584/40/48/600/592/608/616/24/32/56/16/64/72 map to capture offsets 0/8/16/24/32/40/48/56/64/72/80/88/96/104. The new pass snapshots initialized cells only for closed private address graphs. Mutable and escaping fields keep their storage. The fixture matches 65,536 executions and emits identical BTF bytes.

LLVM entry allocations: 1,372 / 12,030 bytes before; 1,369 / 10,750 bytes after (1,280 fewer bytes). The helper has 3 objects / 24 bytes. The 760-byte table is eliminated. These are allocation-byte totals before assigned stack layout; rounded call-chain bytes remain pending.

Prior B at source 359f85e7f9: backend exit 1, no object; 409 machine objects / 4,536 bytes; first source diagnostic line 35606. The prior summarizer was run once. Current B is being emitted from the retained pre-storage typed module with the worktree candidate passes; no object, bsame comparison, claim or load exists at receipt time.

| Application | Before | After |
| --- | ---: | ---: |
| bcc | 23/23 | 23/23 |
| cilium | 28/28 | 28/28 |
| katran | 1/1 | 1/1 |
| otel | 6/13 | 6/13 |
| tetragon | 66/115 | 66/115 |
| tracee | 140/169 | 140/169 |
| Total arm64 | 264/349 | 264/349 |
| Named post-5VMIVk | 0/1 | 0/1 |


Backend driver PID 1282841, child llc PID 1282842, started about 07:14Z; expected finish about 07:43Z on 2026-12-07 (completion may be later). Raw outputs: /workspaces/kprog-raw/aframe291/codegen-finished.json, codegen.log.gz, codegen-child.json; product /var/tmp/kprog-tmp/aframe291/post-5VMIVk.bpf.o. Both processes run under the generation-only 6 GiB limit. No guest is running.

Saved chain: /workspaces/kprog-raw/worktrees-saved/kprog-aframe291-20261207T071533Z. Source commit c96183ea7a, starting master 9d3c89bfaa; verification implementation inherited from that master. No production candidate landed.

Exact next step: Read /workspaces/kprog-raw/aframe291/codegen-finished.json after driver PID 1282841 (llc PID 1282842) exits, then run python3 /workspaces/kprog-raw/aframe291/summarize.py once. Its output records machine object bytes and the first source diagnostic. If an object exists, restore the 15 candidates listed in candidate-commits.tsv through c96183ea7a using a fresh task worktree, measure assigned stack offsets and direct call chains rounded to 32-byte frames (512-byte combined limit), package the object for the named request using that worktree's verification path, compare it to the latest retained B using coordinator/tools/bsame.py, and run vindex claim with the request context. Only reserved/different B gets one 16 GiB arm64 guest load, followed by vindex add and vlog.py. Retained or busy results get no load. Land only on the named gain. If no object exists, use the first backend diagnostic and stack summary to name the next storage reduction. No fresh frontend generation has run in this step.

Blocker: assigned stack layout and the first checker verdict depend on backend completion. Receipt: kprog/results/verify-tasks/aframe291/README.md.
