The frozen check on image `ace9079b34af` closed at 21:30:52Z. OTel, BCC,
Cilium, Tracee, and Katran have application status `ok`. Tracee completed
169 native replacements and both workload phases; all 66 measured active
post-phase program IDs are native. Both stress-ng invocations returned 0
with requested duration 10 seconds (actual 10.034298106 and 10.036590085).
This supplies application evidence for the Tracee writable-global fix.

Tetragon has application status `error`: `execve_send` fails native linking
on `probe_read` after three successful native replacements. The selected
source declares that name as a static helper function pointer. The common
compiler made every mutable local declaration interposable, including helper
slots whose values stay at their initializers. Those slots belong to the
existing constant-call optimization. Source globals that receive writes or
whose addresses escape retain their shared application data-map binding.
LLVM's existing global-use analysis supplies that distinction for all apps.

The six wrapper case commands return 0; the application result and native
failure ledger identify the failed Tetragon startup. The controller records
`functional_pass=false`, and full timing remains with the coordinator after
the actual native/application/work evidence closes. The complete ledger is
`core-header-route-20261128/local-data-final-20261128T2132Z.json`; its closed
raw check is archived by the existing bounded-part recipe.
