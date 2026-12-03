# Producer body compilation and header-contract boundary

Proof commit: e633f2946f15be70e4283dc83f4c25e13696675b. Baseline commit: f6578ba27770ad1b1c1b0170d9fa8c3e8455b12c.

X86ProducerPushBody and X86ProducerSubBody now compile from current source. Each contains a noncomputable section around its imported producer definitions. The proof-source change is +6/-0 lines across two modules; runtime production code is unchanged. Removing the added section annotations and their terminators restores every baseline source byte, including all theorem statements and proof bodies. source-preservation-scoped.json records the exact comparison. The other two target modules remain unchanged.

The four-target batch moves from 0/4 successful current-source builds to 2/4. The baseline body builds report noncomputable dependencies; SubAllocated and SubReadSite then report missing body artifacts. The first section attempt reports missing explicit unnamed-section terminators. The scoped attempt builds both bodies with empty compiler logs, then exposes the downstream header migration. Every attempt, source patch, compiler log and resource receipt is retained.

All 12 public body theorem type/axiom query pairs pass on the fresh artifacts. Their closures contain no sorryAx or Lean.ofReduceBool. BodyQueries.lean is the checked suite; PublicQueries.lean records all 19 target query pairs for the follow-up, including the seven queries whose two modules remain blocked. The full dependency scan, earlier 353 blocked modules and 1,317-query suite remain open.

## Current-source boundary

X86ProducerHeaderSource.localName and SourceLocal now use Fin 19. X86ProducerHeaderReady.source_block, preserve and from_call still quantify Fin 24, and SubResources retains Fin 24. Current-source diagnostic builds of HeaderReady and SubResources both report the corresponding Fin 24/Fin 19 application mismatches. HeaderReady.current also reaches the default heartbeat limit. SubResources.views supplies four fields to the current five-field X86CallFrameComplete.View; its words field requires a shared-tagword load witness. SubAllocated.from_call reports a dependent generalization failure at HeaderReady.from_call. SubReadSite.from_body reports a Fin 24/Fin 19 kernel application mismatch. Their logs also report remaining noncomputable definitions.

These are source-level consumer migrations. dependency-boundary.json names source hashes and retained import artifacts; several downstream provider artifacts still resolve to the shared .lake build. The overlay is a dependency set and this receipt counts only the fresh target and diagnostic builds listed below.

## Verification and inventory

CPUs 16-19, Lean -j2, sequential invocations and the retained 8 GiB summed-PSS guard apply. All 15 invocations record memory_cutoff=false. Both successful body build logs are empty. The body-closure log contains 12 axiom reports. summary.json records every exit, resource observation and log hash.

| Build/query | Exit | Seconds | Peak PSS KiB | Memory cutoff |
| --- | ---: | ---: | ---: | --- |
| X86ProducerHeaderReady-boundary | 1 | 17.64 | 1854896 | False |
| X86ProducerPushBody-baseline | 1 | 53.60 | 5101967 | False |
| X86ProducerPushBody-body | 1 | 50.74 | 5100952 | False |
| X86ProducerPushBody-scoped | 0 | 55.67 | 5101587 | False |
| X86ProducerSubAllocated-baseline | 1 | 0.88 | 506970 | False |
| X86ProducerSubAllocated-body | 1 | 1.09 | 589633 | False |
| X86ProducerSubAllocated-scoped | 1 | 2.02 | 1791405 | False |
| X86ProducerSubBody-baseline | 1 | 69.20 | 5050192 | False |
| X86ProducerSubBody-body | 1 | 63.74 | 5052024 | False |
| X86ProducerSubBody-scoped | 0 | 53.08 | 5052412 | False |
| X86ProducerSubReadSite-baseline | 1 | 0.38 | 139543 | False |
| X86ProducerSubReadSite-body | 1 | 0.37 | 171024 | False |
| X86ProducerSubReadSite-scoped | 1 | 4.46 | 1906137 | False |
| X86ProducerSubResources-boundary | 1 | 1.99 | 1827608 | False |
| body-closure | 0 | 2.29 | 1797345 | False |

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Application counts are source inventory of application-named ClightRefinement modules and theorem/lemma declarations, including private/protected declarations. report.py computes both git trees and checks the successful logs. These counts are independent of full dependency-build status.

The kprog/verify tree is unchanged. This proof-only step performs zero stock-verifier loads and zero timing runs. Pointer-valued unsigned-long ADD remains at its imported boundary.

## Handoff

Next step: migrate X86ProducerHeaderReady and X86ProducerSubResources to the current 19-entry header and shared-tagword View, beginning with their retained boundary logs and current HeaderSource, HeaderLocals, EntryReady, HeaderViews and X86CallFrameComplete definitions. Rebuild any required current-source providers in dependency order; the retained artifacts do not establish current-source compatibility. Then finish the noncomputable-definition migration and current-source builds of X86ProducerSubAllocated and X86ProducerSubReadSite, and run all 19 PublicQueries.lean pairs. Continue with the full dependency scan and 1,317-query suite using coordinator/cx/formal16/topo-guarded.py and PublicQueries-final-source2.lean adapted to the current artifacts.

Start from this directory's run.py, compile.sh, BodyQueries.lean, PublicQueries.lean, boundary.sh and dependency-boundary.json. Compiler products are /var/tmp/kprog-tmp/formal56/lean, populated with per-file links to formal55 and fresh target artifacts for the two body modules. Failed target outputs are absent. boundary.sh writes diagnostic artifacts outside the import overlay. Raw logs and receipts live on the PVC here. Commands run from /workspaces/repository with stdin /dev/null.

This session completes the two-body compilation repair and records the next source-contract diagnosis. No external blocker. The remaining internal blocker is the header/provider migration described above.
