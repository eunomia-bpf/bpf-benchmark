# AArch64 countdown helper-return edges

2026-12-12. The first filter candidate B remains refused: 2222446 processed instructions, 320-byte stack, sequence of 65537 jumps at B5908. Its indexed log is /workspaces/kprog-raw/cxa-amaploops/filter-verdicts2/arm64_qemu_corpus_19700101_000003_665543-post-5sOQk2.log.gz. Acceptance remains 277/326 verifiable, 277/349 total.

The production predecessor map marks helper continuations with None. The initial pattern exercise lacked those markers, so the countdown rewrite was excluded in production. Commits dc958ebd77 and 839517b18e distinguish the internal return from a known C helper from other entries; native subroutine calls that leave iterator scope retain the native loop. The copy-bound walk now handles unresolved entry markers explicitly. Both changes follow kprog/docs/design.md and retain native semantics. The production plan now contains four active BPF countdowns in the filter proof object. All 30 loop tests pass.

Corrected generation and frame measurement run under driver PID 152986, with one generation worker and the explicit ARM64 KERNEL_BTF. Raw output: /workspaces/kprog-raw/cxa-amaploops/countdown-returns/. Argument-generation PID 150974 is paused only during this generation slot and is resumed in finally. The driver waits for the existing first-load queue, claims the corrected B, records its actual verdict, and, on acceptance, lands cxa-amaploops through wt.sh and harvests exact native-byte/context twins. Earlier execve_send B is loading in the existing continuation, PID 148477; its outputs are /workspaces/kprog-raw/cxa-amaploops/round2-verdicts/.

The retained kernel is 7.0.0-rc2+; Linux 6.19.6 verification remains unperformed. Native inputs, the verifier loader, paper and benchmark settings are unchanged. Both earlier verdicts and new B versions remain retained.

Next: read countdown-returns/result.json and continue.log. If accepted but landing needs continuation, resolve the forward integration and run wt.sh land cxa-amaploops, then run the harvest.py command with /workspaces/kprog-raw/cxa-amaploops and cxa-amaploops. Only actual landed gains enter the census. Then continue the 16-twin argument-frame family. Worktree creation: 00:07Z; TTL at most three hours.

2026-12-12T00:40Z update: corrected B generated at 839517b18e with a measured 320-byte frame and 320-byte combined call chain. Iterator constructor sites: 9 in the first B, 13 in the corrected B. The corrected B awaits its first serial load after the existing execve_send load; argument generation PID 150974 has resumed.
