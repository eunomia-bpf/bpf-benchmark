# Arm64 range state-growth evidence

Completed the single requested state diagnostic for post-3JT6pR at source ac770445f014da60c78ac4fdb606ef88033d219a through Spark1, using the agenerr21 capture path, a fresh directory and port, and a 16 GiB guest. Every retained input manifest member matched before capture. The image and checker hashes match the retained identities. The indexed refusal remains recorded; this task adds no ordinary verdict load.

The diagnostic ends at B176746 after 16,777,217 processed instructions against 16,777,216. It records max_states_per_insn=33, total_states=447016 and peak_states=600829. The retained rotating state buffer contains 639,036 instruction visits across 4,204 instructions. These visit counts cover the captured buffer.

The most visited sequence, B178672-178680, appears 6,720 times per instruction. It maps to P 0xbc4, `str x25,[sp,#160]`, and the following branch at 0xbc8. B178672 reads fp-192 into R3. Both carry 16 packed tag values; all 16 differ outside slot 42's target nibble. B178673 loads mask 0xfffff0ffffffffff, B178675 clears bits 40-43, and the following operations restore the slot-42 tag. Its incoming edges are B178671 -> B178672 (3,360 consecutive records) and B178670 -> B178672 (3,360 explicit from/to records). analysis.json retains all selected hotspots, state-value differences, predecessor edges and P mappings. The next experiment is a separate complete tag word for slot 42, alongside the existing slot-38 word, retaining every tag value and checking the combined frame bound.

| Application | Before accepted / total | After accepted / total |
| --- | --- | --- |
| Tetragon | 0 / 15 | 0 / 15 |
| Tracee | 0 / 6 | 0 / 6 |

No production change landed. The six restored candidates were saved and the task worktree removed. Source-map preparation checked 217 sampled BTF locations: 216 source locations matched and one had no source location. P-locations.json.gz retains 4,411 P locations. result.md records the exact next production step. submission.json is the original running-job record, now completed by this evidence. The submission receipt is 2bdbc4b44e4b79e3ca9328d16a64db8ab464417b.

Raw evidence remains in /workspaces/kprog-raw/arange75/arange75-diagnostic-result.tar.gz and its extracted diagnostic directory; full-state.log.gz remains compressed. vlog.txt is the summary of the ordinary-sized diagnostic log. diagnostic-terminal.json records terminal metrics from the full rotating state log; its B176746 terminal mapping follows the indexed artifact. instruction-evidence.json identifies the measured slot and the next experiment. No jobs from this task remain running.
