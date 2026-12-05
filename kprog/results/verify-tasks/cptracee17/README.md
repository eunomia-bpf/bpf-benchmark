# Captured count interval diagnosis

Tracee named cohort, x86 request post-3EJcuD: accepted 0/1 before and 0/1 after. This step records the measured cause without a production change, generation, or load. Application-wide counts remain with the census.

The retained B generated at 558638fe48 is executable-equivalent to the indexed refusal generated at ecfd38c48c. Its digest is `bbc0ac1551a294da0433d5eb1a1e2ace73007011d48433358a6dd28777689339`. The read-only index lookup returned retained/refused with one matching load. The earlier verdict stays attached to that B. Its checker summary is B127453, 3,990,324 processed instructions, frames 456+16 bytes, rounded call chain 512 bytes.

The native mask at P0x412b bounds the request by 4,095. The nonzero branch at P0x4676 makes P0x468e's count minus one at most 4,094, and the byte-store index at most 4,093. The current direct CFG bound query returns 4,095 and selects `x86_sim_bpf_copy_scalar8_iter`. The iterator/countdown function text matches 558638fe48. The relevant refusal remains on the ordinary scalar byte-loop path.

The retained instructions identify where the nonzero correlation disappears:

- B125036 loads the captured request from fp-400; B125037..125038 materialize its low word in w3.
- B125058..125061 shift that request into the upper half of fp-256 and store the packed cell. B125062 then tests w3 for zero.
- B125097..125098 reload the packed cell and recover its upper half. The branch refinement of w3 does not refine that packed copy.
- B125099 subtracts one with ALU32; this is the first numeric widening in the identified count construction, allowing zero to become `0xffffffff`. B125109 stores the count at fp-408.
- The retained checker state at B127464 has fp-400 in 1..4,095, fp-256's upper half in 0..4,095, and fp-408 equal to `0xffffffff`. B127106 reloads that limit; B127107 compares the index against it. B127448 reaches index 16,385 and B127453 is refused.

The available checker log retains the later loop states rather than the initial count-construction states. The setup instruction mapping comes from the retained ELF; the differing intervals and resulting loop limit come from the retained checker states. `diagnose.py` reproduces these read-only queries and writes `/workspaces/kprog-raw/cptracee17/evidence.json`; a compact copy is retained here.

The higher-priority workspace instructions and repository AGENTS.md say “不允许建立任何新的 worktree” and require the single checkout. COMMON.md instead requires a new task worktree and prohibits shared production edits. This session created no checkout and made no production edit. The existing shared-tree receipt procedure commits this diagnosis.

Next: in the single authorized checkout, preserve the source mask/nonzero-derived limit at its actual use in `x86_countdown_branches`, across register/tag and packed-state materialization. An identity derived from the existing native mask can carry the bound without adding a semantic rejection or runtime guard. Keep the source's zero-count edge and flags. Apply the saved frame/context candidates f3bc92ad05, ecfd38c48c and 558638fe48 through the authorized production procedure, regenerate only post-3EJcuD, compare against the retained B with bsame.py, and claim/load/add only a different unindexed B once. Land only with the named gain. The production-edit/worktree procedure conflict remains to be resolved by the coordinator within the standing single-checkout rule.

No background process remains.
