ARM verification-only off-stack storage, coordinator 2026-11-30T03:16Z.

Architectural bytes use the same private `.bss.kprog_stack` map as x86.
Typed pointer representatives remain local to the stock verifier; aligned
reloads, partial writes, release, and whole-word copies follow the existing
tag rules. Host/Clight storage keeps its existing representation.

The corrected oracle passed 20 host checks and 25 BPF-shadow host checks
under UBSan. Offline ARM generation of the bounded 1024-byte fixture passed;
its deepest explicit R10 access is 144 bytes. `passed-offline/` retains
commands, generated C/B, disassembly and output. Spark KVM supplies the
actual ARM verifier verdict and native execution. Earlier fixture build
failures remain alongside these results.

Runtime retry completed ready-for-Spark-KVM / status0. The first attempt failed with ENOSPC during trusted-loader copy and is preserved in runtime-first-failure. Full retry controller/payloads/logs are in runtime-passed. Only verification products/root were updated; native P/flags were reused and the prior ARM image retired. Current image sha256:d121b2b81550ce0f5a178ace8c481a68b4a29368e733e689c6af5036a4aec516; sole export {'path': '/var/tmp/kprog-tmp/perf/arm64-runner-runtime.image.tar', 'canonical': '/workspaces/repository/.cache/container-images/arm64-runner-runtime.image.tar', 'bytes': 719078912, 'sha256': 'f040526d526cc502c42be00fcdf47099d2ff81ac1dbaee071c4991e27fd7cf17'}. Spark hardware acceptance remains pending; see spark-verify-request.md.

`verify_runtime_artifact.py` verified the exported OCI index -> ARM manifest ->
config digest chain, the archive SHA256, arm64/linux architecture and layer list,
and all 295 source/root payload byte pairs. The image ID is an OCI index digest,
so an initial direct config-digest comparison was corrected; the probe history
is retained in runtime-artifact-verification.json. This is package verification;
actual Spark verdict/native-execution counts remain pending.


Coordinator05:22Z handoff correction: the first Spark attempt failed before every app because RUN_TOKEN was absent; one PID1 then returned while SysRq poweroff was still pending. The init now creates the same random token as Make, retains unique output directories and handles poweroff on every exit. `spark-verify.sh` replaces Spark.mk because the tooling image has no make. Shell syntax and the real corpus argument parser accept the required identity environment; actual Spark shutdown and app verdicts await the coordinator rerun.

The canonical ARM Image's BTF is byte-equal to vmlinux and has126256 types/56411 valid FUNC names. It cannot contain reported FUNC126272. See btf-before-handoff.json and inspect_btf.py: resolve the source/received image mismatch (canonical0977c4b2 versus reported065adde5) before changing pahole or compiler settings. No rebuild is claimed from this offline inspection.


05:30 package refresh completed image973c3d94/exportad2ba78c (295payload pairs verified), with RUN_TOKEN/shutdown/plain-sh repairs. The controller originally ended1 only on retiring already-absent old indexd121b2b8; handoff-controller-ended preserves it unchanged. runtime-handoff-completion.json records independent image/export/root verification and confirmed old-index absence. The packaging code now treats only that exact absence as completed retirement; all other Docker errors propagate. No new image/kernel build was needed for finalization. Current transfer list and hashes are in spark-verify-request.md; Spark acceptance remains pending.


SUPERSEDED by coordinator2026-11-30T05:37Z/operator: "不允许在我们的 benchmark framework 上面叠加东西". The separate Spark verification entry, RUN_TOKEN/init repairs, packet instructions and checked-corpus application wrapper are withdrawn and their executable sources removed. All earlier result files, captures and raw outputs remain historical evidence. Verification belongs inside the unchanged framework check runs: native post loader -> trusted service B verdict flag -> original P regardless of verdict. This directory no longer provides an application verification launcher. Packaging-only READY claims above refer to the withdrawn historical package, not an active workflow. The fixed-load and ARM BTF investigations remain open.


05:48Z removal completed, source/root/image withdrawn entry absent. Image530f71c2/export968d890c (714029056bytes) replaces973c3d94. Original ordinary image configuration and19757 remaining file/link/mode/owner records matched exactly;36 existing root raw files and255 frozen framework/entry source files remain byte-equal. No container was started or ARM instruction executed. Full result and compressed per-file evidence are separate-layer-removal-completed.json and removed-layer-preserved-image-files.json.gz; original raw outputs remain at remove-verification-layer-20261130/artifacts-20261130T054648Z. This is removal, not a replacement verification runner. Normal post loader/service integration and framework check acceptance are still pending.

Coordinator08:16Z recovery: the ARM tar's host scratch target and daemon image were lost after Workspace eviction. The persistent root matches19,753/19,757 archived typed filesystem records directly. The four differences are empty image /etc/hosts and three Cilium startup-generated feature headers; exact archived bytes are available as empty bytes and canonical Cilium source headers (SHA matches). Offline restore_image.py reconstructs that manifest/config, compares the created/exported container without starting it, and saves one regular canonical ARM tar. Import metadata/image ID will be new; this does not claim original archive byte identity, ARM execution, or current post-loader integration. No frozen framework/source/settings or x86 image lock/change.

Coordinator08:16Z item3: spark-btf-identity-audit.json records canonical Image/BTF identities and every retained Spark input. No actual05:20 booted Image/BTF bytes are in that raw directory, so full target comparison is not complete; current direct Workspace SSH is blocked by absent verified host keys, without accepting unknown keys. Progress labels065adde5 differ from current canonical0977c4b2, but labels are not full measured target identity. Correction: a FUNC ID beyond base type count can be split-module BTF; the ID alone does not prove corrupt vmlinux (Linux BTF documentation4.4: https://www.kernel.org/doc/html/next/bpf/btf.html#btf-base-section). Actual target Image, boot BTF and loaded module/BTF.base identities are needed before any rebuild. Also corrected the earlier stage-path limitation: the FROZEN arm64 entry already overrides NATIVE_BPF_ARTIFACTS_ARM64 to vendor/build/native-bpf/arm64/stage; our packaged compiler resources use that correct path. The root recipe's empty default is not the frozen entry's effective stage. Actual runtime flag acceptance remains pending.

Coordinator08:16Z item1 completed (collected 2026-11-30T08:45:24.905330+00:00): recovery PID45432 ended08:28:51Z/rc0. ARM image sha256:1a2235fd25d67a2381f54879a968cf9bfe860c046792a8b9795444c15449eccc and regular canonical export ab05bbca6fb8b2079aac325f1175770eaf6b5e39c75bd70f6cd644a8b2bd1717 (714037760 bytes) restored. All19,757 archived typed filesystem records and original Config match. Independent collection rehashed regular tar, checked its saved config/image ID/ARM architecture, confirmed temporary never-started container removed, unchanged x86 image/export and255 frozen files. image-recovery-completed.json, image-recovery-acceptance.json and full compressed logs retain receipts. New import metadata/image ID differ from lost old tar; this is the prior cleaned runtime content, not acceptance of the new post-verdict loader on ARM.
