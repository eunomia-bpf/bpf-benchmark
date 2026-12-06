Arm64 Tetragon post-JJoagQ: completed

Tetragon post-JJoagQ: 0/1 accepted before; 0/1 after at landed source. BCC, Cilium, Katran, OTel and Tracee: zero named requests.

No production change landed.

Restored candidate chain:
6a8eac8566484e6f82d265c982e898910595a309 Reuse disjoint arm64 spill bytes within aligned words
1e1d08198202e8c15898d3eb9cdbafc525374622 Shorten signed-bound and tail lifetimes in arm64 stack release
29c7d56112ee3ccfb21c16c5c96f737c9bdb5974 Rematerialize known-zero paths of mixed arm64 spill components
b8d0e531b0892ec84d068ac64470ebd5dbb0da72 Group ordered arm64 helper stack release for Tetragon

Direct-access backward CFG liveness at native P0x16e4 reports 49 cells live after the helper call, occupying 408 bytes in the previous placement. The helper-return cell is packed cell 663 at fp-528. The other cells below fp-512 (599, 842, 514) are not live after this call. live-release.json lists all 49 cells and sample accesses; live-cell-placement.json records declaration-order placement. The diagnostic therefore applies the saved disjoint-half allocator de40d05273 to the restored endpoint candidate rather than treating one returned value as the entire 32-byte peak.

Backend diagnostic at candidate 6a8eac8566484e6f82d265c982e898910595a309: frame 544 -> 512 bytes, 32 bytes saved; 73 cells narrowable; zero physical cells below fp-512. The full-width helper-result store moves from fp-528 to fp-224. The diagnostic uses the retained pre-layout MIR and the candidate allocator; full generation receives its separate emitted-frame.json and verdict. Twenty-three focused tests passed. The initial word-copy test collection required its local import path; the corrected invocation passed.

Design correspondence: kprog/docs/design.md:71 specifies the faithful interpreter, 不插任何检查的纯翻译器. Private byte occupancy preserves full-width values and address-taken objects; it changes neither native source bytes nor the checker.

Current verdict: refused. one changed B loaded once and durably indexed; review result, then land on gain or save/drop
Comparison: different: rel .relkprobe/trusted sec kprobe/trusted
Checker summary: /workspaces/kprog-raw/atetframe103/results/atetframe103-001/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ.log.gz	refused	B12233	math between map_value pointer and register with unbounded min value is not allowed	processed=8739	stack=504

Next step: Inspect pipeline-state.json and load-results.json without restarting completed generation or reclaiming a reservation. If the changed B is refused, map the first refusal in its own log through its retained BTF.ext/native source lines; the physical frame diagnostic is 512 bytes. Land only a gained named verdict, then continue the other fourteen requests still without retained acceptance.

Process IDs: {"generate": "510570", "mir-capture": "510571", "pipeline": "511259", "finalizer": "515168"}. Generation outputs: /workspaces/kprog-raw/atetframe103/gen; load state: /workspaces/kprog-raw/atetframe103/pipeline-state.json; Spark upload: /workspaces/kprog-raw/atetframe103/atetframe103-001-result.tar.gz. Expected generation completion: 05:10–05:15Z; the load follows the relay launch.

For atetframe100/post-BZEDvA: the restored endpoint/tail change plus de40d05273 packing yields a 512-byte post-JJoagQ diagnostic frame with 73 narrowable cells; the helper return stays full width at fp-224. Its half/pipeline-state.json currently reports a path error naming arm64_qemu_corpus_19701101_000003_665543-post-BZEDvA; the actual request uses 19700101. Continue only the unfinished first-verdict step, preserving existing claims.
