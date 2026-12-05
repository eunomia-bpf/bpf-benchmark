# arm64 Tetragon scalar lifetime measurement

Tetragon named-cohort acceptance is 0/16 before and 0/16 after. Other applications retain their counts. Production commits: zero. New stock-checker loads and claims: zero. Current-master full generation and the retained-MIR experiments are recorded separately.

| Request | Current master full generation | Retained MIR, current shaping | Split and reuse | Scalar32 map candidate |
| --- | ---: | ---: | ---: | ---: |
| post-BZEDvA | 856 B (864 rounded) | 672 B | 680 B (704 rounded) | 608 B |
| post-JJoagQ | 856 B (864 rounded) | 672 B | 676 B (704 rounded) | 608 B |

Current-master generation used detached worktree base 26d295af24, its own kprog/verify/gen.py, ARCH=arm64, the recorded arm64 kernel BTF, two workers and a separate 6 GB address-space limit on each generation process. Both full-generation objects differ from the retained atetframe26 objects. baseline.json records object paths and identities. These 856-byte direct frames already exceed the chain cap, so they remain generation measurements without stock-checker verdicts.

The experimental inputs are retained before-prologepilog MIR from /workspaces/kprog-raw/atetframe26/mir/{BZEDvA,JJoagQ}.mir.gz. The experiments therefore measure this MIR with current shaping code rather than represent full regeneration from current source. Existing fold, narrowing, rematerialization and frame reuse produce the 672-byte measurements.

lifetimes.py builds a two-lane reaching-definition graph for each eligible eight-byte direct spill cell. Full writes define both lanes; four-byte writes define only the low lane. Full reads join the required definitions. Only live predecessor edges are joined. Address-taking and other excluded accesses retain their original cells. It separates the 63 mixed cells into 1,673 and 1,649 components. The conservative classification identifies 1,283 and 1,250 components with exclusively four-byte scalar accesses; 387 and 398 full-width components remain unclassified. Three and one additional components have locally known scalar full-width writes. The complete component/access evidence is /workspaces/kprog-raw/atetframe32/lifetimes.json.gz.

The split-only experiment assigns disjoint components separate MIR cells, narrows cells observed only through four-byte accesses, and invokes existing frame reuse. It produces 680 and 676 bytes. Its objects differ from their 672-byte references; the recorded results remain distinct.

map_live_v3.py moves only the scalar32 components into a separate scalar global within .bss.kprog_stack. Pointer and unclassified full-width components remain in local storage. Every reload is LDW32, retaining the unsigned 32-bit value range. This experiment restores that width range; narrower relational facts are a remaining investigation. Its temporary registers use physical-register liveness keyed by block and instruction position. A temporary with a live value is preserved in one typed scratch cell. The implementation rewrites 177,015 and 172,466 accesses and uses 434 and 348 temporary saves. Both compilations succeed, producing 608-byte direct frames, with 533,737 and 530,420 instructions. Both objects differ from the most recent atetframe31 measurement objects according to bsame.py.

The remaining direct-frame excess is 96 bytes before any callee contribution. instruction-evidence.json records the deepest accesses: B18205 for post-BZEDvA and B63747 for post-JJoagQ, both at offset -608. These are frame-access indices, not stock-checker refusal indices. Actual chain measurement and stock-checker acceptance have not been obtained for these experiments.

The first map experiment read an undefined temporary register and ended with compiler exit status -6. The first liveness revision also ended with exit status -6; its line-text key could merge distinct instruction occurrences. The final revision uses block/position keys. Those compiler diagnostic logs remain under /workspaces/kprog-raw/atetframe32/ and large logs are compressed. They are compiler outcomes, not checker verdicts.

The experiment follows the design's requirement that the faithful interpreter expose the same memory, pointer and control-flow semantics to the stock checker. It changes private spill representation and adds no source-level condition. Source changes have not been proposed for landing because the measured frames remain above 512 bytes. All results and logs are retained on the PVC. Timing and performance paths were outside this task.

Cleanup: rebuildable compiler intermediates under /var/tmp/kprog-tmp/atetframe32 were removed after measurement. Raw objects, logs, component evidence and scripts remain on /workspaces.
