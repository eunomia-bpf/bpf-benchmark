Arm64 computed map-address observation

Saved production candidate 107179b30b preserves the computed map address at the existing null observation and restores a6606c2c8b's linear packet end identity. It follows design.md's faithful interpreter and pure translation sentence. Native recovery and atomic effects remain in the translation. The checker and P are unchanged.

B at a6606c2c8b was refused at B7208 after 4,415 processed instructions, stack depth 248 bytes. B7208 maps to P0xbf8 (the second atomic update); P0xbe4 and P0xbf0 form x22+16 and x22+24. The lookup calls at P0xa1c/0xa48 have nonzero edges at P0xa28/0xa54; P0xa60 copies the value to x22. B7194 tests the map value against -16; B7197 supplies scalar address 8 to the second update. LLVM reassociated the first computed-address null observation across its offset. The candidate places the existing tied-register identity operation before that observation, retaining its actual computed-pointer operand for ordinary checker typing.

Seven linear-end recognition cases pass. Six host modular-address observations pass, including wrap to zero. A focused BPF compile retains pointer+16 followed by a zero comparison. instruction-evidence.json, unit.json and pointer.dis contain the evidence.

Generation attempt 0 omitted ARCH=arm64 and stopped at native ELF architecture validation (0.746 s, maximum child RSS 98,516 KiB). Its logs and generation error remain in /workspaces/kprog-raw/aframe174/gen. No B was loaded by that attempt. Corrected generation uses ARCH=arm64, the retained arm64 kernel BTF, the candidate worktree's gen.py and a 6,291,456 KiB address-space bound. The guest path uses 16 GiB outside that bound.

Only post-m1Ugyx is selected. The driver compares the new B with aframe172 through bsame.py and then claims its context through the shared index. Same B, retained verdict and busy claim all stop before loading; a reserved claim permits one first load. The relay request aframe174-002.sh targets spark1; aframe174-001 was canceled before execution. The driver durably adds an actual verdict before completing.

Accepted / manifest totals, baseline carried from aframe172; pending generation and load add no acceptance:

| Application | Before | After |
| --- | ---: | ---: |
| bcc | 23/23 | 23/23 |
| cilium | 27/28 | 27/28 |
| katran | 1/1 | 1/1 |
| otel | 6/13 | 6/13 |
| tetragon | 66/115 | 66/115 |
| tracee | 137/169 | 137/169 |
| All | 260/349 | 260/349 |

Generation PID 75526, comparison/load driver PID 75527, transfer server PID 74156. Expected generation output: /workspaces/kprog-raw/aframe174/generation-1.resource.json and gen2/*/trusted_arm64.bpf.o. Expected load output: /workspaces/kprog-raw/aframe174/aframe174-000-result.tar.gz, records.json and driver.done. Generation normally takes about 100 seconds; relay execution follows its next poll, then one guest load. No timing or paper work ran.

Next step: collect the changed B's single indexed verdict. If post-m1Ugyx gains acceptance, restore the saved candidate with current freeze-open evidence in a fresh task worktree and land through wt.sh. Otherwise map the new first refusal to P using the generated intermediates. Never reload this B to reconfirm. Counts remain those above until landing and census. The current task worktree must be dropped after packaging or ended generation and before its 3-hour TTL.

Receipt commit 3f5b722ea7 records the cause and focused checks. Cleanup PID 77131 saves candidate 107179b30b and drops the task worktree after packaging, generation error, or a retained verdict. Its outputs are worktree-removal.log and worktree-removal.rc. Production remains a saved candidate until acceptance is recorded and it lands.

Corrected generation completed in 93.318 seconds with maximum child RSS 2,544,072 KiB (6,291,456 KiB address-space bound). bsame.py reports different executable/relocation content from aframe172. The generated object retains two atomic updates, at B7345 and B7353; the first computed-address null test is B7343 against zero. Its maximum frame-relative offset is 256 bytes; the checker frame report is pending. The shared index claim returned 1 (reserved), and aframe174-000-input.tar.gz is packaged for its one first load. aframe174-002.sh remains in the relay request directory. The worktree was saved and dropped successfully (worktree-removal.rc = 0); candidate 107179b30b remains in the repository object store and the saved worktree receipt. Generation PID 75526 and cleanup PID 77131 have completed. Driver PID 75527 and transfer server PID 74156 remain active.

Next action: execute the pending Spark relay request, collect aframe174-000-result.tar.gz, and read the single indexed verdict in records.json. On acceptance, restore candidate 107179b30b in a fresh wt.sh worktree and land it. On refusal, map its first instruction to P. The next continuation must preserve this reserved claim and must not reserve or load the B again.
