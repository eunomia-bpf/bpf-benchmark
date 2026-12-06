Arm64 post-JJoagQ: completed

Tetragon named cohort: 0/1 accepted before; 0/1 after at landed source. BCC, Cilium, Katran, OTel and Tracee: zero named requests. The other fourteen requests remain conditional on a gained named verdict.

No production change landed.

Candidate commits:
03c2eab4edaabd1520184dd17b6b788063b6f37b Preserve proven arm64 frame offsets at native stack accesses
256df8d35cd87ec16ba44ad063528cb71620a26a Reuse disjoint arm64 spill bytes within aligned words
3496eefeda48c953e4a1c75446af93a5907311dc Shorten signed-bound and tail lifetimes in arm64 stack release
37b160101b98a4956df65eb35ac436c1b1abf424 Rematerialize known-zero paths of mixed arm64 spill components
c78f05c9425c9b05e23059e40ef6d1e0a561f685 Group ordered arm64 helper stack release for Tetragon

Source analysis at P0x13fc gives SP -144 or -128; its original -48-byte pre-indexed store gives SP -192 or -176 at P0x1400 in four call contexts. The generated identity expression carries this finite SP range before the original memory operation. Every analyzed context must have an exact integer frame offset; unknown and external aliases supply no narrowing. Original writeback, data stores and release effects remain in order. No additional branch or source acceptance predicate is emitted.

Design: kprog/docs/design.md specifies a faithful interpreter, 不插任何检查的纯翻译器. Twenty-eight focused tests passed.

comparison.txt: different: btf rel .relkprobe/trusted sec kprobe/trusted
vlog.txt: /workspaces/kprog-raw/atetframe105/results/atetframe105-001/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ.log.gz	refused	B97079	invalid func unknown#-1	processed=1852	stack=400
emitted-frame.json: {
  "sections": {
    ".text": {
      "deepest_direct_access": 0
    },
    "kprobe/trusted": {
      "deepest_direct_access": -432
    }
  },
  "below_fp512": []
}

Current verdict: refused.
Next step: Read instruction-evidence.json and its native label, restore the saved candidate chain in a fresh task worktree, and address the newly measured first refusal. Keep all indexed verdicts; do not reload this B.
