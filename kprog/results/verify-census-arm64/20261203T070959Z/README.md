# arm64 per-program census continuation

Run `/workspaces/kprog-raw/acensus14`; generation and fresh load artifacts retained under `/workspaces/kprog-raw/acensus13`. Receipt UTC 20261203T070959Z.
Five completed translations were loaded once across spark-9773 and spark-d5fe: one accepted and four refused. Verification source commit `c6db3ef927932077af2c9cbe7b9507c483d222f9`. Nine additional original batch results were collected: two accepted and seven refused.

| Application | Before accepted / loaded | After accepted / loaded | Baseline accepted / with P |
|---|---:|---:|---:|
| bcc | 23/23 | 23/23 | 22/23 |
| cilium | 24/27 | 24/27 | 10/27 |
| katran | 1/1 | 1/1 | 1/1 |
| otel | 4/5 | 4/5 | 4/6 |
| tetragon | 49/104 | 49/104 | 49/114 |
| tracee | 47/94 | 50/103 | 62/154 |

Total 151/263 accepted, 112 refused, 52 pending, 10 generation failures. Against the 12-02 baseline: 16 gains and 8 losses.

Each verdict retains its generation source commit, source end commit, B hash and phase. The table merges the predecessor snapshot, the nine newly available original batch results and the five fresh translations. The current-master census remains in progress. Earlier source identities and verdicts remain in the preceding receipts and raw archives.

Both guests returned status 0, supplied all five verdicts, and powered off normally. Spark and Workspace SHA256 match for both input and result archives; all 51 input members match the recorded identities. post-5FEYzJ spans two receipt commits during generation; source-range-audit.json records the empty diff across generator, stock-path, verification and runner paths.

Fresh results:
- post-lqCV6u: accepted, processed 4136516, stack 400.
- post-5FEYzJ: refused B14983, scalar lookup key R2=20 after loading 0 and adding 20; processed 4863, stack 384.
- post-72bGZy: refused B10159, lookup key offset 224 of a 224-byte auxiliary map value; processed 4919, stack 400.
- post-99gl2T: refused B9776, invalid func unknown#-1; processed 12174, stack 392.
- post-bbLKpz: refused B22348, lookup key offset 272 of a 272-byte auxiliary map value; processed 8299, stack 384.

Baseline accepted-to-refused requests; each remains a separate follow-up problem. The source below identifies the observed B, and introducing-commit attribution remains pending:
- `post-1VzzDW` (tracee), source `68d042b2c6efe79720de6c7d18e7455654b52601`, phase `acensus13-01-a`.
- `post-5FEYzJ` (tracee), source `e6be8544639e07caf6386a3b7b9c64c3d80bfb47`, phase `acensus14-01-a`.
- `post-72bGZy` (tracee), source `0d5cece0c5effbb0383c691b9e9e44fe699d232f`, phase `acensus14-01-b`.
- `post-99gl2T` (tracee), source `4835fb29d48f95eeed7bda41f8fb0b15a2daf263`, phase `acensus14-01-a`.
- `post-HXZjsk` (tracee), source `e0c678616dc8a1dcefbd5347e945d01896bc792e`, phase `batch085`.
- `post-LxrrUp` (tracee), source `4588f815159d898b32560d0847ce9e826dce3700`, phase `batch092`.
- `post-MopIOX` (tracee), source `b1bd539dec4d4d4eebeb3c6779fc3a06f4734f16`, phase `batch094`.
- `post-bbLKpz` (tracee), source `b24be55200774f3bfff704c79176df4ab20eba54`, phase `acensus14-01-b`.

Next: continue original workers with index-inputs.py --collect and acensus4-index.py, starting the merged index from this receipt identities.json[retained]. After afuncm2 lands, refresh the affected remaining Tracee losses (post-1VzzDW, post-LxrrUp, post-72bGZy, post-bbLKpz) only if generated B changes. post-5FEYzJ has a scalar lookup key; post-99gl2T and post-HXZjsk have unknown-function refusals (afuncm1 owns post-HXZjsk). Attribute introducing commits only for losses still refused after affected-source refresh; keep byte-identical B verdicts.

No production paths changed. No timing runs. The acensus13 generation process finished with rc=0; original acensus2 workers and scheduler were preserved.

New original baseline loss post-MopIOX: refused B12415, scalar lookup key; processed 4861, stack 384. Its source is b1bd539dec4d4d4eebeb3c6779fc3a06f4734f16; the generation end is 0d5cece0c5effbb0383c691b9e9e44fe699d232f. new-originals-source-audit.json records all changing source ranges among the nine newly collected original results. This is a separate follow-up problem alongside the seven preceding baseline losses.

Source-range follow-up: post-MK9IhI spans a change to kprog/arm64/micro-prog/generate_micro_sim_proofs.py during original generation. Generate it once more at a stable source and keep the original result; load only if its B differs. The other eight newly collected original results have unchanged source across their recorded ranges. Retained generation PID 619773 and scheduler PID 1108493 were running at handoff.
