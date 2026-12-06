Arm64 post-JJoagQ: completed.

Tetragon named cohort: 0/1 accepted before; 0/1 after at landed source. BCC, Cilium, Katran, OTel and Tracee: 0 named requests each before and after. Fourteen other requests remain for generation after a gained post-JJoagQ verdict lands.

No production change landed.

Candidate commits:
f080b97745f88f7798277c5bb1af83dbfa2e4d1d Preserve proven lookup tags at arm64 native memory bases
8427b734512d0b6e186cfd43ebd7ce505cb35797 Preserve proven arm64 frame offsets at native stack accesses
3ef9000c9c3bb2e0892773f1758442530af52899 Reuse disjoint arm64 spill bytes within aligned words
abdd5a3aecdb017dcfb1cbde51d2b252f1a1d4d5 Shorten signed-bound and tail lifetimes in arm64 stack release
9606f9927e021077c580e17a4444f718028f4c73 Rematerialize known-zero paths of mixed arm64 spill components
ced6b4f6bb988775cee17100bd113eefcd467105 Group ordered arm64 helper stack release for Tetragon

Native P0x30 returns process_call_heap (25632-byte value); P0x3c copies x0 to x20. Whole-program native must analysis retains this nonnull origin at P0x3f8 (ldr x19, [x20, #96]) across direct calls and exact frame cells. In retained B at 03c2eab4ed, B94742 stores tag 6 to fp-332, B97012 reloads it with interval 0..4294967295, and B97016 retains a map-value payload from fp-288. B97079 is refused after 1852 processed instructions. The relocation-tag alternative is a scalar half-spill precision loss; the native analysis excludes that origin. Evidence: instruction-evidence.json, source-provenance.json, spill-log-slices.json and retained-source-mapping.json.

The candidate retains the map-value tag at a memory base only when the whole-program native must fact proves a nonnull lookup value. The payload and native operation remain unchanged; unknown, nullable and conflicting origins emit no assignment. Design: kprog/docs/design.md specifies specialization of a faithful interpreter followed by ordinary static checking. Thirty-three focused arm64 tests passed, including five tag tests and ten provenance tests.

comparison.txt: different: btf rel .relkprobe/trusted sec kprobe/trusted

vlog.txt: /workspaces/kprog-raw/atetframe108/results/atetframe108-001/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ.log.gz	refused	B874	math between map_value pointer and register with unbounded min value is not allowed	processed=3700	stack=408

emitted-frame.json: {
  "sections": {
    ".text": {
      "deepest_direct_access": 0
    },
    "kprobe/trusted": {
      "deepest_direct_access": -412
    }
  },
  "below_fp512": []
}

Current verdict: refused.
Next step: Read new-refusal-evidence.json, emitted-frame.json, pipeline-state.json and saved candidate chain; address the newly measured first refusal without reloading this indexed B.
