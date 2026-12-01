# x86 per-program verification, HEAD c4c0275fa3 image, OTel and Tracee, 2026-12-01

Image `sha256:61acff21ea20756152282ced384140dc305adc09cf453501b44f25012baa3a6a`. Image rebuilt from HEAD c4c0275fa3 (receipt `image-receipt.json`, equality with HEAD in `image-vs-head.json`). Frozen `make check`, defaults (one 10 s sample per app, stats on), one guest of 4 vCPU and 16 GB on CPUs 8-11 per app, OTel then Tracee. Compiler intermediates of finished requests deleted as the runs went (`intermediates.json`). Entry log: `entry-check.log`.

Snapshot 2026-12-01T14:37:24.878022+00:00. Counts are emitted verdicts.

| App | Accepted / emitted | Requests without verdict | State | Failure classes by last verifier line |
|---|---:|---:|---|---|
| otel | 6 / 14 | 0 | completed (suite status completed) | scalar provenance: 7; old state: R0=P-64 R1=scalar(smin=0,smax=umax=0xffffffff,var_off=(0x0; 0xffffffff)) R2=P6 R3=scalar(smin=smin32=0,smax=umax=smax32=umax32=255,var_off=(0x0; 0xff)) R4=map_value(map=per_cpu_records,ks=4,vs=5000,off=3970) R5=map_value(map=.bss.kprog_stac,ks=4,vs=256) R6=Pscalar(smin=smin32=0,smax=umax=smax32=umax32=9,var_off=(0x0; 0xf)) R7=map_value(map=kprog_unspec,ks=4,vs=8) R8=map_value(map=.bss.kprog_stac,ks=4,vs=256) R9=map_value(map=per_cpu_records,ks=4,vs=5000,off=3971) R10=fp0 fp-8=0 fp-16=P24576 fp-24=map_value(map=per_cpu_records,ks=4,vs=5000,off=3968) fp-32=map_value(map=per_cpu_records,ks=4,vs=5000) fp-40=scalar() fp-48=ctx() fp-56=map_value(map=per_cpu_records,ks=4,vs=5000) fp-64=6 fp-72=????P6 fp-80=map_value(map=per_cpu_records,ks=4,vs=5000,off=56) fp-88=map_value(map=per_cpu_records,ks=4,vs=5000,off=60) fp-96=map_value(map=per_cpu_records,ks=4,vs=5000,off=76): 1 |
| bcc | 0 / 0 | 0 | not run | none observed |
| cilium | 0 / 0 | 0 | not run | none observed |
| tetragon | 0 / 0 | 0 | not run | none observed |
| tracee | 0 / 0 | 0 | not run | none observed |
| katran | 0 / 0 | 0 | not run | none observed |

Files: `verdicts.json.gz` (per-program verdicts), `programs.tsv`, `summary.json`, `check-logs.tar.gz` with `log-manifest.json`.
