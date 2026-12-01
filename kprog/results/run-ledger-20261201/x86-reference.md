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
