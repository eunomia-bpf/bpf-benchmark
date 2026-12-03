# arm64 Tracee range translation findings

Run: atrrange, continued 2026-12-03. Source base: da15e797e861f086984514c587125f904ca66017.
Per-program load utility source: 90eb95b995f2dd20e4f33995d7b83b62bc32ca9f.

The candidate lowers adjacent unsigned CMP/branch pairs to direct comparisons, keeps the same NZCV values, and expresses complete high-slice comparisons as equivalent bounds on the original 32-bit value. The edited source files and hashes are retained in candidate.patch and source.sha256.

The change follows the design sentence in kprog/docs/design.md: use a faithful target-ISA interpreter, a pure translator that inserts no checks. The candidate changes B generation. P and the stock checker retain their recorded sources.

## Counts

The full Tracee baseline has 62 accepted, 92 refused and 15 requests without P. The application has 154 requests with P.
The 72 newly generated and individually loaded requests have before counts {'refused': 25, 'accepted': 47} and after counts {'accepted': 50, 'refused': 22}. The checked subset lost 0 previous acceptances. Full-application after counts remain incomplete.
The 21 named requests start at 0 accepted / 21 refused. Their candidate outcomes are {'refused': 14, 'accepted': 3, 'generation-error': 4}.

| Request | Before | Candidate |
|---|---|---|
| post-3mXO9a | refused | refused |
| post-B0KoCB | refused | refused |
| post-B8AtyB | refused | refused |
| post-BaOvv0 | refused | refused |
| post-FALQqL | refused | refused |
| post-HjFXMH | refused | refused |
| post-LZV15h | refused | refused |
| post-MK9IhI | refused | refused |
| post-NKrkzP | refused | refused |
| post-OS7OZf | refused | accepted |
| post-RWetOk | refused | refused |
| post-TnsNgx | refused | generation-error |
| post-X3m69G | refused | generation-error |
| post-bdmdyi | refused | generation-error |
| post-djjiwy | refused | refused |
| post-jJuo6l | refused | accepted |
| post-nlZ2UW | refused | generation-error |
| post-r9Lp3W | refused | refused |
| post-tOqwks | refused | refused |
| post-xQk7Ho | refused | accepted |
| post-zxoS6w | refused | refused |

## Instruction evidence

P-instructions.json records the native instruction addresses and comparison windows for each request. comparison-evidence.json records the baseline B register state and failing instruction, candidate load tail where one exists, and generation identity for each request. verdicts.tsv names each outcome and its retained raw log.

The accepted named requests are post-OS7OZf, post-jJuo6l, post-xQk7Ho.

For post-RWetOk, P at 0xaba18 extracts bits 8 through 15 with ubfx w9,w8,#8,#8, compares the result with 124 at 0xaba1c, and on the successful path forms the address using w8,uxth at 0xaba24. B instruction 4895 masks the comparison temporary with 65280 and instruction 4896 compares it with 31999. The address operand at instruction 4897 is independently masked with 65535 and keeps that upper bound. The candidate complete-slice matcher excludes this truncated slice, so this request remains a B-side range-information task.

For post-NKrkzP, the candidate reaches B instruction 53275, a one-byte read at offset 256 of the 256-byte simulator stack map. This is a separate remaining translation question; the recorded instructions do not establish a P-side defect.

Other completed named requests retain the exact stock-checker refusals in verdicts.tsv, including processed-instruction limits, jump-complexity limits and pointer arithmetic types. Their range progress does not constitute acceptance.

## Delivery and next work

The candidate was saved and the detached task worktree dropped. The mandated commit helper unconditionally enters the shared tree and updates master; it cannot create the detached worktree commit required by the task workflow. Production therefore remains unlanded. The shared-tree commit contains this receipt and saved evidence.

Generation failures include LLVM ERROR: out of memory under the inherited 4294967296-byte address-space cap. A full-application check needs a generation arrangement within the task memory allowance before a production change can land.

Next: provide worktree-aware support in the mandated commit helper, restore the saved candidate in a fresh task worktree, address the truncated-slice offset in post-RWetOk, and continue newly generated per-program checks for the remaining refusals and the full application.

Raw logs and manifests: /workspaces/kprog-raw/atrrange/. Each retained run keeps its own result. The baseline snapshot is baseline-verdicts.tsv; local branch/NZCV checks recorded 694566 observations and rendering checks recorded 11 cases. Timing remained frozen.
