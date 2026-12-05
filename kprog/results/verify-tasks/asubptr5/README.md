# arm64 Tracee continuation

Tracee cohort accepted/retained-refused: 0/7 before and 0/7 after. The seven requests are post-5BycZy, post-7Qnv2s, post-Fa3tiZ, post-NgKbN3, post-XNsb6b, post-hy9rXv and post-zxouP5. These are cohort counts; application-wide counts remain with the coordinator census.

The inherited round at candidate 90b2fba0bd6e0c4695780f073e1225158d6751b0 reused seven retained-index refusals with zero loads. Six frames use 480 B and post-zxouP5 uses 512 B. Six first refusals are at B10790; post-zxouP5 first refuses at B17101. round1-records.json preserves those exact associations.

Round2 at 8d82469c1b6c004f5238de90af028c9edf2c4c7e recorded seven generation errors because the readonly declarations lacked platform byte-copy and value adapters. Round3 at 5c4fe98b8f recorded seven generation errors because the relative include did not resolve in the generated source directory. generation-diagnostics.json records both compiler diagnostics.

Round4 at 173cc5cf05 generated all seven with an include resolved from the repository root. All seven bsame comparisons report different. Five changed B received one first load each after index claim; post-XNsb6b reused an indexed refusal; post-zxouP5 generated a 552 B frame and received zero loads. Six candidate frames use 496 B and have refusals at B10927. programs.tsv, program-evidence.json and round4-records.json retain the exact identities, contexts, comparison results and logs.

The source copy reads type_size_table[type]. The native table is a 64-byte object at offset 8 in .rodata, and its bytes equal the request globals. Type 6 has size 1. The six checker paths reach a byte read at task_info_map offset 200 with a 200-byte value after a copy offset of 48. source-bound-evidence.json records the native table, source sites and P instructions. A genuine source semantic refusal has not been established; the candidate has not preserved the finite source bound in a form the checker uses.

Candidate commits 57a5609bd7, 90b2fba0bd, 8d82469c1b, 5c4fe98b8f and 173cc5cf05 are saved under /workspaces/kprog-raw/worktrees-saved/kprog-asubptr4-20261205T071152Z. Production changes have not landed. The worktree was dropped after the seven generation outcomes and all permitted first loads completed. Raw output stays under /workspaces/kprog-raw/asubptr4/. Both Spark workers completed, the round4 driver completed, and the round4 transfer server was stopped.
