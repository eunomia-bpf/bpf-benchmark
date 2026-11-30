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
