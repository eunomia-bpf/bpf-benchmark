# Range tag lowering for the Tetragon fill

Candidate ee0dd7b5d62ca61b5a216728ebbd64ce9a15723e restores the counted native-byte induction from 8d82a2b6ef and moves fill scalar-tag erasure to one range operation. The byte stores preserve released-stack observations. Copy lowering retains its per-byte tag effects. This follows design.md: specialize a faithful target-ISA interpreter and give B to the stock checker.

Named application: x86 Tetragon, 14 requests sharing the post-13aOPX B. Before: 0 accepted / 14 refused. Source and verification-tool hashes are in source.json. The production candidate has +52/-13 lines and two freeze evidence rows.

Validation: 287,776 actual range-erasure cases matched individual-byte cell erasure, including pointer clearing. Compiled old/new store macros matched 6,336 fills across offsets, lengths and destination tags, including filled bytes, tags and released-stack observations. Tests and receipts are separate from the production code.

Generation completed. bsame.py reports different B from xtetlimit6/gen. Frame: 496 bytes; rounded section sum: 512 bytes. The load driver claims the bytecode once and adds its stock-checker verdict to the shared index; same bytecode or a retained verdict stops before loading. Guest loads run outside the generation memory limit.

The changed B is refused at B64357/P 0x22f0 after 16,777,217 processed instructions. After: 0 accepted / 14 refused. See result.md and state.json for the next step. Raw output: /workspaces/kprog-raw/xtetlimit7/.
