# Config byte-prefix name exclusion proof

The actual caller local-name list is split into 13 segments of at most 64 names. Kernel-checked segment certificates compose into width_absent through variable_names_source. The full Arm64CiliumCallerConfigBytePrefix module compiles in 39.76 seconds with peak PSS 5297321 KiB under the existing 8 GiB guard on CPUs 16-19.

The width, tag_read and execute theorem type and axiom queries pass. The retained 1317 public axiom queries also pass. Their printed closures contain neither sorryAx nor Lean.ofReduceBool; imported assumptions remain visible in the query logs.

Proof commit: 622149c492cfa7d5ebe295a583a772e90d1e72f1. Production changes: +0/-0. Proof changes: +21/-1.

The inventory counts tracked ClightRefinement modules and theorem/lemma declarations, including private declarations.

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568 / 4647 | 568 / 4661 |
| BCC | 0 / 0 | 0 / 0 |
| Katran | 0 / 0 | 0 / 0 |
| OTel | 0 / 0 | 0 / 0 |
| Tetragon | 0 / 0 | 0 / 0 |
| Tracee | 0 / 0 | 0 / 0 |

The predecessor full scan covers 2166 modules with 2 failed and 353 blocked. This session compiles the ConfigBytePrefix module and runs the named closure queries. A new full-library scan remains pending.

Next: migrate X86CallFrameClear.lean to the shared-tagword contract using the retained formal16/pending-shared-tagword.patch and pending-shared-tagword.json, then run the full dependency scan to expose remaining dependents. The full-scan entry is formal16/library-readonly.py with its topo-guarded-initial.py and direct-cache.json. Pointer-valued unsigned-long ADD remains at its imported boundary.

All raw compiler output, commands, hashes and source patches are in logs/. Zero stock-verifier loads and zero timing runs were performed.
