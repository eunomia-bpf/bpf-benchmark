# x86 comparison snapshot lifetime evidence

The task restored comparison candidates as765b40e747,3849fe12a4 and a101414dc1. Candidate9699135a15 adds reconstruction from an exact full-width frame snapshot for an individual four-byte comparison lifetime in a mixed-width frame cell. Candidate76e3eae542 checks snapshot-to-comparison and comparison-to-spill intervals separately. Each affected reload must have the selected unique reaching predicate store. Every intervening root write, including32-bit stores, prevents reconstruction. Wider dependent reads retain the original lifetime. Fourteen focused tests pass.

The retained post-0s9h2j object at2fba750ce3 has an808-byte frame and832-byte rounded chain. No new checker verdict or application count is reported by this receipt. Generation from the current task worktree is running; its source identity history records the candidate correction during generation. The generation tool preserves that attempt and generates under the corrected content identity.

The analysis traces every store of the99 eight-byte cells live out at bb.55666:29,279 stores, including11,067 immediate stores and698 stores with merged reaching register definitions. Forty-five cells also have32-bit accesses. The peak-point reverse analysis records23,497 reaching store/entry definitions:29 cells have a single reaching store;10 cells include an entry path. These are static CFG alternatives. The frame entries have empty IR names; store memory operands retain typed IR provenance where present. Full instruction records are in instruction-evidence.tar.gz and /workspaces/kprog-raw/xframe73/.

Two remaining comparison lifetimes have exact unchanged snapshots. Cell314's predicate store at bb.190480 index3 uses source r5, shifted at bb.190440 index6, and root310 stored at bb.190440 index5. Its reload is bb.190598 index19; the root checks visit41 and119 block intervals. Cell319's predicate store at bb.188127 index3 uses root314 stored at bb.188109 index5 before the shift at index6. Its reload is bb.188267 index35; the checks visit19 and141 block intervals. The implementation additionally bounds the proof on both sides of each defining comparison, then checks every dependent reload and its width.

| Application | Named accepted before | Named accepted after | Retained application before | Retained application after |
| --- | --- | --- | --- | --- |
| Tetragon |0/33|0/33|68/116|68/116|
| Tracee |0/19|0/19|132/165|132/165|

Counts retain census25 and xframe72. post-ule59I and post-vH7E0H were not regenerated. No vindex claim or guest load has been made. The candidates are committed in the task worktree and remain unlanded pending the named-request result.

Background generation:PID55912, /workspaces/kprog-raw/xframe73/generation.log, generation.exit and generation.finished. Dependent bytecode comparison and frame measurement:PID60011, finish.log, bsame.log, layout.log and measurement.json. Expected completion is around2026-12-05T23:05Z; the heavy compilation may run longer. The active worktree was created around22:39Z and expires by01:39Z; land or save/drop before that deadline.

Exact next step: inspect generation.exit and finish.exit, source identity history, bsame.log and measurement.json. If a different B has a rounded call chain at most512 bytes, create the request context, claim its index key and perform one stock-checker load outside the generation memory limit; record the verdict with vindex add. Land only on a named-request gain. Otherwise preserve the measured cause, save/drop the candidate worktree and commit the updated receipt. Remove compiler scratch when its consumers have finished. Retain all logs, instruction evidence and result records.
