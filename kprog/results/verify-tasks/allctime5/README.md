# arm64 object emission through compact MIR debug locations

Production 2261e4706e is landed and pushed on master: 81 additions and one
deletion in kprog/verifier_shaping.py; zero test lines. The allctime5 task
worktree was removed by wt.sh land. Design reference: design.md step 2,
the faithful interpreter specialized into B for the stock verifier.

Arm64 frame allocation now compacts handler lexical scopes to their source
file and owning DISubprogram and interns duplicate DILocation nodes with
inlinedAt chains. Subprogram argument metadata, types and labels remain.
All 164 asm-goto target markers remain. Machine bodies and nondefinition
text match after resolving source locations; compaction is idempotent.

Run allctime5, retained Tetragon post-7d0EC6 ordered MIR:
677444 metadata nodes become 12100; 115986839 bytes become 49058161.
Compaction: 3.689114 seconds. llc-18 object emission: 69.523657 seconds,
exit 0, with basic-block-sections=labels retained.

| Application / named programs | Before accepted / refused | After accepted / refused |
| --- | --- | --- |
| BCC, post-80LhYn, post-OgtDO4, post-d5zFH7, post-qyiA5g, post-xRmL2O | 5 / 0 | 5 / 0, retained |
| Tetragon, post-7d0EC6 | 0 / 1 | 0 / 1, retained |

Each BCC object was emitted through the actual frame_allocation entry using
its retained before-MIR as the frontend result. Each matches both its
same-source uncompressed object and its already loaded allctime3 object
with bsame.py: executable instructions, relocations, maps/data and BTF.
func_info matches completely, with one record before and after per sample.
The retained loads used kprog/verify c48aec208e. vlog.py reports accepted,
processed instructions 8, 7, 8, 8 and 8. No new load was needed.
Application-wide counts remain with the coordinator census.

The large object also preserves executable instructions, relocations,
data and func_info against the allctime2 diagnostic; func_info has one
record in each. Its BTF differs because the earlier diagnostic removed
retained argument metadata: this candidate keeps the ctx name and original
prototype. large-btf.diff records that difference. This clarifies the
production commit message's broad statement that the large object matches:
its executable content matches; its BTF does not match that diagnostic.
The retained post-7d0EC6 verdict remains refused at B0: invalid write to
stack R10 off=-592 size=8, processed instructions 1. The newly emitted
large object has not been loaded; its diagnostic comparison is not a
new acceptance result.

Raw data and emitted objects: /workspaces/kprog-raw/allctime5/.
evidence.json retains commands, comparisons, timing, source hashes and two
initial diagnostics: an unmapped debug-alias parser failure, fixed before
this emission, and a comparison against the older corpus object before
selecting the already loaded same-source allctime3 object. The first small
object was reused after the comparison-script restart; it was emitted once.
The reproduction scripts use the landed generator at master. Large MIR
inputs and products are under /var/tmp/kprog-tmp/allctime{,5}/.

## Next step

Use master 2261e4706e for future arm64 generation and the coordinator census.
The bounded emission task is complete. Preserve the old allctime3 generation
and allctime4 probe until their existing jobs finish. At this checkpoint
allctime4 probe driver 1757755 and llc 1757796 remain active; do not land its
superseded d79749c102 candidate. Read the allctime3 result.md handoff and
/workspaces/kprog-raw/allctime3/gen/*post-7d0EC6/gen.json before completing
its outstanding generated-B comparison and any changed-B load. Its worktree
is still needed by the existing generation. No infrastructure blocker was
observed for this task.
