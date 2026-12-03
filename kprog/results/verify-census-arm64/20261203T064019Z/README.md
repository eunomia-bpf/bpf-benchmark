# arm64 per-program census continuation

Run `/workspaces/kprog-raw/acensus13`. Receipt UTC 20261203T064019Z.
Fresh Tracee regression translations: {'refused': 1}. Each generated B was loaded once on spark-9773 or spark-d5fe with verification-tool commit `c6db3ef927932077af2c9cbe7b9507c483d222f9`. The source start/end commit and B SHA256 are recorded per request in identities.json.

| Application | Before accepted / loaded | After accepted / loaded | Baseline accepted / with P |
|---|---:|---:|---:|
| bcc | 23/23 | 23/23 | 22/23 |
| cilium | 24/27 | 24/27 | 10/27 |
| katran | 1/1 | 1/1 | 1/1 |
| otel | 4/5 | 4/5 | 4/6 |
| tetragon | 49/104 | 49/104 | 49/114 |
| tracee | 47/88 | 47/94 | 62/154 |

Total 148/254 accepted, 106 refused, 61 pending, 10 generation failures. Against the 12-02 baseline: 15 gains and 8 losses.

The table merges the preceding receipt, newly collected original worker results, and fresh Tracee regression results. Earlier translations and verdicts remain preserved in their run archives. Every row names the actual source commit; the full current-master census remains in progress. records.tar.gz preserves retained records and checker logs; the fresh input/result archives preserve the new B, proof, requests and guest evidence.

Remaining baseline accepted-to-refused requests, each a separate follow-up problem:
- `post-1VzzDW` (tracee), source `68d042b2c6efe79720de6c7d18e7455654b52601`, phase `acensus13-01-a`; refreshed B loaded once; introducing-commit attribution pending.
- `post-5FEYzJ` (tracee), source `d30b94638069744297efea74d65e89a84f517770`, phase `batch062`; current-master load and introducing-commit attribution pending.
- `post-72bGZy` (tracee), source `0a27d3ffa0a3b14ebfa68f928cb42919c73c5e07`, phase `batch048`; current-master load and introducing-commit attribution pending.
- `post-99gl2T` (tracee), source `23829825fc9a6327034eb0bb431d2186da51c2c3`, phase `batch069`; current-master load and introducing-commit attribution pending.
- `post-HXZjsk` (tracee), source `e0c678616dc8a1dcefbd5347e945d01896bc792e`, phase `batch085`; current-master load and introducing-commit attribution pending.
- `post-LxrrUp` (tracee), source `4588f815159d898b32560d0847ce9e826dce3700`, phase `batch092`; current-master load and introducing-commit attribution pending.
- `post-bbLKpz` (tracee), source `0a27d3ffa0a3b14ebfa68f928cb42919c73c5e07`, phase `batch049`; current-master load and introducing-commit attribution pending.
- `post-lqCV6u` (tracee), source `694de620c9bb314224566dbc63c79e61fa249477`, phase `batch042`; current-master load and introducing-commit attribution pending.

Next: collect retained workers with index-inputs.py --collect and acensus4-index.py. Start the merged index from this receipt identities.json[retained]. Generate fresh B for old refusals/generation failures affected by later generator changes; load each new B once. For baseline losses still refused at current master, bisect only those losses to identify the introducing commit.

No production paths changed. The retained acensus2 workers continue.

The unchanged-source unknown-function refusal post-HXZjsk keeps its retained verdict and is assigned to afuncm1. Refresh requests.tsv contains the six Tracee losses affected by intervening generator changes. The initially started seven-row generation queue may also finish an unused post-HXZjsk product; that product is excluded from packaging and loads. source-change-audit.json records the source comparison. The newly loaded baseline losses remain separate follow-up problems; generator-commit attribution follows only for those still refused.

Completed refresh: `post-1VzzDW`, generation source `68d042b2c6efe79720de6c7d18e7455654b52601` through `13f85224a129f6fa98674ac106ba3cf37ad5d07b`, refused at B10236: `R2 min value is outside of the allowed memory range`, processed 9103, stack 416. At the lookup helper call R2 is `.bss.kprog_stac` map value offset 224, value size 224; the helper reads a 4-byte key. The old retained B refused a stack write at B80440. The new baseline loss `post-LxrrUp` has the same B10236 refusal, processed 9087, source and generation identity in verdicts.tsv. Both excerpts are retained.

The fresh guest returned 1/1 verdict, status 0 and normal shutdown. All 12 input archive member digests matched the recorded identities. Workspace and Spark input SHA256 both equal `4c431b8fcfb37916fcb9ed34ae51f3f18fd1452ea63413c45ce81a18999c0504`. The generation start/end range contains no changes to generator, verifier, stock-path or runner files. Verification-tool commit: `c6db3ef927932077af2c9cbe7b9507c483d222f9`.

Exact next step: retain the active acensus13 generation queue (PID 1411635, wrapper 1411633). Read `/workspaces/kprog-raw/acensus13/generate.log` and `gen/*/gen.json`; package completed requests absent from `fresh-identity.json` with `python3 /workspaces/kprog-raw/acensus13/package.py acensus14-01`. Read each phase TSV and launch only nonempty phases on the Sparks using `/home/yunwei37/kprog-verify/acensus13/load.py`; the acensus13 script and paths stay in use for this queue. Collect with acensus13/collect.py. Start the next merged census index from this receipt identities.json[retained]. Keep post-HXZjsk excluded from loads: its source is unchanged and afuncm1 owns that problem. After the fresh verdicts, bisect the still-refused baseline losses (including post-1VzzDW and post-LxrrUp), one generation/load per point; each loss is a separate follow-up problem. Continue collecting the original acensus2 workers.
