# Recoverable scalar MOV reads, 2026-12-03 07:20:01Z

Candidate 99d6c2d09fdb21322cefa283832661f6a84e00bf contains 39 production lines in two files and is preserved in /var/tmp/kprog-worktrees/kprog-xexload2. Its patch is /workspaces/kprog-raw/xexload2/candidate.patch. Landing follows the remaining per-program loads.

Design.md Boundary Rules requires explicit lowering of native memory operations and their fault behavior. The proof generator reconstructs native_link/src/x86.rs:x86_load_sites for decoded MOV-family memory-to-GPR reads with a destination other than RSP. A scalar source is read with bpf_probe_read_kernel at the native width. Successful reads apply the original register width, high-byte lane and sign extension; a fault clears the entire GPR. Typed source routes retain their existing representation. The native linker, P, checker and verification tools retain their existing sources.

The predecessor's 210 mapped refusals contain 168 reads (163 MOV, five MOVZX) selected by that existing recovery rule and 42 other operations (33 stores, three comparisons, six divisions). All 168 have a GPR destination other than RSP. Among the 168 mapped refusing read sites, reconstructed recoverable reads total 168 and plain reads total zero. inventory.tsv records this classification separately for every request. This is reconstruction from the existing linker rule; the retained objects have no exception-table section or installed-entry sideband.

| Application | Before refused reads | Recoverable reads | Plain reads | After accepted | After refused | Pending loads | Other operations |
|---|---:|---:|---:|---:|---:|---:|---:|
| bcc | 2 | 2 | 0 | 1 | 0 | 1 | 0 |
| cilium | 24 | 24 | 0 | 0 | 0 | 24 | 5 |
| otel | 4 | 4 | 0 | 0 | 0 | 4 | 2 |
| tetragon | 46 | 46 | 0 | 0 | 0 | 46 | 0 |
| tracee | 92 | 92 | 0 | 0 | 0 | 92 | 35 |

post-9830Es changed from refused at B6697, R1 invalid mem access 'scalar', processed 1760, to accepted, processed 1934, stack depth 88. The generated B hash is 64379e9eddd21612d4717bea5001d4bf1b47c7d39c3ae50dc376d03f49b3727f. Generation used the exact two-file candidate diff before its commit. pilot-receipt.json binds that diff, object and verdict. The load used verification-tool commit c6db3ef927932077af2c9cbe7b9507c483d222f9; run_guest.sh SHA256 d110b7989eca3ff65d21ca0feb208ddb7eb8818350cebdf15b95a284449fc2cc and verify_guest.py SHA256 8c78220f6301f928e987fa7fde24854c12131b6a581461e3222a03eb0d65cd56. Python compilation, diff whitespace checks, the commit hook and this stock-checker load passed.

At 2026-12-03 07:20:01Z, the remaining 167-request generation has 21 generated and 0 errors recorded. Generation runs as PID 1482371 with two workers on CPUs 18-19. Raw requests, logs, generated B and intermediate receipts live in /workspaces/kprog-raw/xexload2/. counts.tsv records this snapshot; the ongoing job writes later generation records there.
