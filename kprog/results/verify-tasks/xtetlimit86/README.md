# xtetlimit86 comparison-chain diagnostic

The retained post-13aOPX bytecode from b1449f073e is being captured once with the established x86 state-log runner. Its SHA-256 is ef8eb0ab694608b26bb54e82752627f81f510fb0895c10f2ae2cd1c1bc6c653b. This diagnostic preserves its indexed refusal; no ordinary load was repeated. diagnostic-identity.json names the current guest verifier script commit and hash. The diagnostic runner and analysis script are retained here.

The native region P0x1cf5-P0x20fb contains 240 instructions, 17 calls, 53 branches, and 29 full-width r12 comparisons. native-cfg.json retains the decoded instructions. predicate-chain.json pairs native predicates with conditional branches and lists shared rejoin targets. comparison-bytecode.json records 61 bytecode instructions near the comparison dispatch and prior stop. The source map, retained under /workspaces/kprog-raw/xtetlimit86/B-source-map.json, maps 2,680 source records to native instructions using exact local BTF text matches.

The common rejoin P0x1cf5/P0x1cfa reloads native state before P0x1d1f. The alternate rejoin P0x20b8-P0x20da preserves the prior comparison flags consumed by P0x20dd. Source records for the P0x1d6e full-width comparison occur at several bytecode positions. These are static observations; the diagnostic histogram is needed to identify dynamic state multiplication. Histogram counts describe records in the retained rotating log window.

Saved commit fc9fea6e64 restores f4574e23cc and b1449f073e on master 8f263e42aa, with full comparison operands and the bounded cursor representation. It adds no new lowering and produced no new bytecode. Its worktree was saved and removed through wt.sh drop. The gain criterion has not been met and nothing was landed.

| Application | Accepted before | Accepted after | Refused before | Refused after |
| --- | --- | --- | --- | --- |
| Tetragon | 0/14 | 0/14 | 14/14 | 14/14 |

Representatives remain 0/2 accepted. Other applications retain their counts. result.md records the running diagnostic PIDs, expected output paths, expected completion, and exact continuation. Full raw capture output stays on persistent storage under /workspaces/kprog-raw/xtetlimit86/diagnostic/.
