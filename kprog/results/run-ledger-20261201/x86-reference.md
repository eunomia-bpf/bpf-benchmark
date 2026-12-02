# x86 reported numbers (2026-12-01)

Operator 2026-12-01 18:2xZ: "x86 用重跑过后的 1.330 的数据."

Image d29537538491 (source 28feb1363), batch x86-rotate-20261129-d295, with Tetragon stats on from the repeat x86_kvm_corpus_20261129_161924_845761 (batch x86-tetragon-repeat-20261129).

| app | per call | stats-on run |
|---|---:|---|
| OTel | 1.026 | x86_kvm_corpus_20261129_130906_071641 |
| BCC | 1.075 | x86_kvm_corpus_20261129_133456_574900 |
| Cilium | 1.297 | x86_kvm_corpus_20261129_140110_450623 |
| Tetragon | 1.299 | x86_kvm_corpus_20261129_161924_845761 |
| Tracee | 2.476 | x86_kvm_corpus_20261129_145401_376024 |
| Katran | 1.202 | x86_kvm_corpus_20261129_152222_296206 |
| geomean | 1.330 | |

The rotate's own Tetragon stats-on run x86_kvm_corpus_20261129_142751_966728 measured 0.738 and stays in the ledger.

2026-12-02 19:5xZ (coordinator, operator 2026-12-02: "arm / x86 的 bcc 都不需要写进论文里面."): the kprog paper (yunwei37/kprog-simulator-in-ebpf 55f581ab63) leaves BCC out of the reported application performance. sections/6-results.tex: BCC removed from the earlier-revision throughput list, the verified-path performance sentence and Table tab:apps; geometric means over the five reported applications (OTel, Cilium, Tetragon, Katran, Tracee): per-run 1.388 (six with BCC: 1.330), throughput 1.285 (six: 1.235), earlier-revision throughput 1.431 (six: 1.349). sections/7-limitations.tex: five applications reported. BCC verification statements (verified path, 25 programs) are unchanged. All recorded runs keep their numbers.
