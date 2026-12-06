# arange153: copy-tail frame and first-load results

The two pending requests from arange152 completed with 504 B static frames (512 B rounded), down from 576 B. Each first load was refused at B15418 after 16,777,217 processed instructions. The indexed results remain attached to fbeb27cf07. Both logs were summarized with vlog.py. Identity checks and vindex additions completed in arange152's existing collectors.

B15418 maps to generated line 8197 in the unsigned-minimum relation block associated with P0xafc/P0xb00. Both source-line checks matched. The first refusal identifies the processing-limit position, rather than a per-site visit total. instruction-evidence.json records the B and native-proof hashes, exact generated expression, instruction bytes, frame sizes and preceding diagnostic evidence.

The other two named requests retain arange147's refusals without further loads. Their static frames remain 472 B. comparison-summary.json records the existing bsame.py comparisons and retained index matches. collected-verdicts.json records the two existing claims, their completed first loads and indexed keys. The accompanying compressed logs and Spark identities retain the evidence.

No named acceptance gained, and no production change landed. Both task worktrees were saved and removed; server PID 419448 was stopped after both results were collected. Counts remain Tetragon 0/17, Tracee 1/6, and arm64 census reference 263/349. result.md names the exact next step: obtain one counter histogram for the new pair before selecting the next lowering change.
