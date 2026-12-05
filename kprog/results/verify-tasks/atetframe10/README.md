# arm64 Tetragon source-stack address lifetime experiment

Completed the frame-cause alternative for the sixteen named requests. Tetragon retained acceptance is 0/16 before and 0/16 after. All sixteen earlier refusal records remain in programs.tsv. The input ledger's Tracee acceptance remains outside this task. Zero checker loads, zero claims, zero new verdicts, and zero performance runs.

Saved candidates: 7043d15cb6, Resolve arm64 paired payloads beside their tag reads; e6c3491281, Materialize arm64 source-stack storage at each access. Neither landed. The final cumulative production delta is +88/-26, with three freeze-opening rows and zero test lines. Changes follow kprog/docs/design.md:105, the faithful ISA interpreter specialized to the target program.

The baseline is master 238080f73a plus the saved 6144f06052/a77a4b697d prerequisite patches. It includes the current low-tag layout. The earlier 640 B state at 63fa188a2d keeps its existing record. The paired payload ordering measured 800 B on both representatives and was removed from the storage candidate. The final candidate uses a tied identity operand to materialize the stack-storage base at each byte or word access; its native interpreter expansion retains ordinary array indexing.

| Candidate | Request | Frame B | Accesses below -512 | Comparison to retained 63fa188a2d B |
| --- | --- | ---: | ---: | --- |
| baseline | post-BZEDvA | 800 | 1442 | different: rel .relkprobe/trusted sec kprobe/trusted |
| baseline | post-JJoagQ | 800 | 1442 | different: rel .relkprobe/trusted sec kprobe/trusted |
| paired | post-BZEDvA | 800 | 3950 | different: rel .relkprobe/trusted sec kprobe/trusted |
| paired | post-JJoagQ | 800 | 1448 | different: rel .relkprobe/trusted sec kprobe/trusted |
| storage | post-BZEDvA | 696 | 842 | different: rel .relkprobe/trusted sec kprobe/trusted |
| storage | post-JJoagQ | 696 | 3352 | different: rel .relkprobe/trusted sec kprobe/trusted |

Deepest-slot evidence:
post-JJoagQ: slot 498 at -696 B; defining source operations [['0x297c', 'add sp, sp, #0x30']].
post-BZEDvA: slot 503 at -696 B; defining source operations [['0x29bc', 'add sp, sp, #0x30']].

*-origins.json.gz retains stack-slot layouts, exact B accesses, source positions and machine references. *-values.json.gz retains reaching definitions and source-operation chains. generation-records.json.gz binds each output to its recorded generation identity. Executable comparisons used bsame.py. The completed paired first-attempt outputs were retained; a bookkeeping commit changed the source identity and caused automatic second compilations, which were stopped without loads. stopped-duplicate.json.gz lists those processes. The storage generation used the stable committed candidate throughout.

Raw output and scripts: /workspaces/kprog-raw/atetframe10/. Saved worktree: /workspaces/kprog-raw/worktrees-saved/kprog-atetframe10-20261205T071328Z. Worktree removed after analysis. No candidate adds a checker verdict. Application-wide totals remain with the coordinator census.
