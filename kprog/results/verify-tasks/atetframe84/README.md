# atetframe84: Tetragon candidate verdict and source mapping

The inherited post-BZEDvA pipeline completed successfully and recorded one checker refusal for B generated at `d454dcbaf4`, using verification source `c65d03ba6587`. Its bsame comparison was different; read-only index lookup confirms exactly one matching load. This task collected that retained result without another generation, claim or load.

The generated B has 118,805 direct frame accesses, a minimum direct offset of -512 and zero accesses below -512. The checker reports stack depth 504 and refuses B10441 after 645,438 processed instructions because `r1 ^= -1` acts on a register with map-value-pointer type. The earlier B at `704b3db24c` retains its B290402/fp-520/P0x1470 refusal and 56,311 processed instructions.

BTF associates B10441 with generated line 34662. Rendering the retained native proof with the candidate source confirms P0x301c, `adds x2, x8, #0x8`, in `filter_file_type`; native disassembly independently confirms that instruction and its following `b.pl`. The instruction and source evidence, object hashes, indexed verdict, comparison and frame summary are retained alongside this receipt. Raw outputs remain under `/workspaces/kprog-raw/atetframe82/` and `/workspaces/kprog-raw/atetframe84/`.

Acceptance counts remain Tetragon post-BZEDvA 0/1 to 0/1 and its frame group 0/16 to 0/16. Other applications received no generation or load. The remaining fifteen requests are the continuation after a named acceptance lands.

The fourteen candidate commits were saved by `wt.sh drop atetframe80` at `/workspaces/kprog-raw/worktrees-saved/kprog-atetframe80-20261206T031430Z/`, and the worktree was removed. The inherited HTTP server was stopped after its command line was checked. The inherited frame-placement diagnostic continues with its PIDs and output paths in `result.md`.

The next compiler step is to examine ADDS flag lowering at P0x301c and preserve both pointer typing and the source condition flags. `result.md` records the exact continuation and current landing blocker.
