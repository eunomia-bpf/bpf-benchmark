# x86 scalar condition-value lowering

Tetragon named cohort: 0/14 accepted before, 0/14 after. Request post-13aOPX represents the shared B. The remaining thirteen requests retain their earlier verdicts. Other applications are outside this task. No production change landed.

Candidate 3555516932cae943a721ea6e3e286a7f9d9db7e4 follows restored candidates a7ca77e856, 9bec56fea5 and ea77d71113. It preserves comparison-form zero flags by default, including P0x23d3/P0x23d6, and removes unconditional OR32 arithmetic flag materialization. A straight-line instruction analysis selects narrow register-only CMP/TEST/AND/OR/XOR followed by equality SETcc and a complete flag overwrite. Memory operands, incoming edges, transfers and further flag consumers stop selection. Selected producers emit an equivalent unsigned zero value after the normal handler; all remaining architectural flags retain the handler's values. This is specialization before verification under design.md step 2.

The selection check identifies 13 producers, including P0x22ab/22b4/22f3/22fc/2337/233f in the measured condition-word block. Six exclusion cases cover a conditional branch, memory operand, wide comparison, incoming edge, noncontiguous region and symbolic operand. Generated-source inspection confirms 13 materializations, all six measured CMP/OR producers and unchanged P0x23d3/P0x23d6 comparisons. The main frame is 512 bytes; the helper section uses zero stack bytes.

Generation completed in 73.8 seconds at source 3555516932. bsame.py reports different against the latest retained narrow candidate B from xtetlimit28. vindex claim exit 1 reserved its new key; one stock-checker load refused it at B27992 after 12691153 processed instructions: the sequence of 65537 jumps is too complex. B27992 maps to P0x1866, the native equality branch to P0x1875. instruction-evidence.json preserves this mapping and the refusal window. add.json durably records the refusal; lookup.json reports retained refused under key 9abe7c2734144e00b20966bba5180dcdf8fd60ac72d3d997d33c5c232d6c4742. No ordinary load was repeated.

Generation used CPUs 8-19 and one process limited to 6 GB. The guest load ran outside that limit. verification-tool.json records the verification source hashes at the candidate commit. The generated source and all raw outputs remain at /workspaces/kprog-raw/xtetlimit30/. No background jobs remain. Compiler scratch was removed after generation and mapping.

Exact next step: restore saved candidate 3555516932 and its three prerequisites in an authorized task worktree. Use the permitted one diagnostic state capture for this B with /workspaces/kprog-raw/xlsframe13/diagnostic/run.sh and state_log.c, then histogram visits and state distinctions around P0x1866/P0x1875 and the measured P0x22a5-P0x2349 condition/offset block. Keep its indexed refusal as recorded and perform no second ordinary load. Preserve P0x23d3/P0x23d6 comparisons in the next semantic-preserving lowering change, compare the changed B, claim, load once if reserved, and land only on a named acceptance gain.

Blocker: the named requests gained no acceptance; this candidate remains saved and unlanded. The first measured refusal is now the jump-sequence processing limit at P0x1866.

Saved candidates: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit30-20261205T215640Z. The task worktree was removed.
