# Tetragon stats 开在同一镜像 d29537538491 上重跑一段（2026-11-29）

- 协调者 16:17Z 的决定：d29537538491 的 rotate 里 Tetragon stats 开得 0.738x（eBPF 736.7 / 原生 997.8 ns），perf 查到热的原生代码和 4ac11a36f634 那一代逐字节相同（kprog/results/x86-d295-tetragon-regression-20261129）。同一镜像再跑一段，分清镜像里的变化和运行间的波动。
- 做法：冻结入口 `make -C kprog/perf/one-image rotate ORDER=tetragon/observer STATS=1`，负载设置全用入口默认（3 × 180 秒）；计时锁、镜像共享锁（`chain.sh`）。16:17:40Z–16:44:14Z，rc 0。原始日志在 `/workspaces/kprog-raw/coordinator/x86-tetragon-repeat-20261129`，运行目录 corpus/results/x86_kvm_corpus_20261129_161924_845761。
- 结果（05-29 解析器，`summary.tsv`）：每次调用 **1.299x（eBPF 768.6 / 原生 591.6 ns）**。

| 同一代码的三次 stats 开 | eBPF ns | 原生 ns | 每次调用 |
|---|---|---|---|
| 4ac11a36f634 rotate（03:19Z） | 794.8 | 641.0 | 1.240x |
| d29537538491 rotate（14:27Z） | 736.7 | 997.8 | 0.738x |
| d29537538491 重跑（16:17Z） | 768.6 | 591.6 | 1.299x |

- 结论：0.738x 是运行间的波动，镜像里的变化为零。波动集中在原生一侧（591.6–997.8 ns，eBPF 一侧 736.7–794.8 ns），协调者交给 perf 查它的来源。
