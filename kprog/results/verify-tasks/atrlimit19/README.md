# Arm64 Tracee read-assembly tag preservation candidate

This session completed a compiler-effects diagnosis and started one candidate
batch. At 2026-12-03 08:29:26Z the first program was still compiling.
Newly generated B objects: zero at that checkpoint. New verifier loads: zero.
Production commits: zero. The running task worktree is retained for continuation.

| Application | Scope | Before retained accepted | Candidate after |
|---|---|---:|---|
| Tracee | post-BYpc61, post-JKA8lH | 0/2 | not loaded |
| Tracee | five-request exploration-limit group | 1/5 | not measured |

post-1Pr8DN retains its earlier acceptance; it is the third candidate request.
Other applications were untested. No census or timing run ran.
Both retained target logs report B120363, 16777217 processed instructions,
stack depth 440. retained-summary.txt records the one-line summaries.

## Compiler-effects diagnosis

asm-memory.c is a small compilation probe, compiled with clang-18 -target bpf
-O2 -S -emit-llvm. It is not an application verification result.
asm-memory.ll shows that an explicit memory input on volatile load assembly
still has only the nounwind call attribute; clang does not emit a read-only
memory effect. The nonvolatile empty address-opacity assembly gets
memory(none). In the snapshot variant the post-assembly value is constant 11;
the compiler retains both assembly statements and the memory access.
The private_tag variant also folds its local tag to 11. These observations
motivate preserving the existing tag value, rather than assuming a scalar tag.
They do not establish a full-program acceptance result.

## Candidate and running batch

Source base: b9bd2aa78af800c68c2a2adcb03e7a06c788bb06.
Verification driver: c6db3ef927932077af2c9cbe7b9507c483d222f9.
Worktree: /var/tmp/kprog-worktrees/kprog-atrlimit19.
Raw files: /workspaces/kprog-raw/atrlimit19.
Scratch: /var/tmp/kprog-tmp/atrlimit19.

candidate.patch makes empty address opacity nonvolatile, saves/restores the
private tag array around native-width read assembly, and includes the earlier
bpf_task_pt_regs nonalias classification. Stores and helper tag transfers keep
their existing paths. The design sentence followed is: specialize the faithful
interpreter to P, compile B, and submit B to the stock verifier (design.md,
compilation pipeline step 2). The candidate remains unlanded.

The batch runs gen.py from this worktree with one worker and a 16-GiB virtual
memory ceiling. requests.tsv names the pair and post-1Pr8DN. PID 1630087 is the
batch shell, 1630089 gen.py, 1630136 the current service, and 1630167 the active
compiler at the checkpoint. handoff-status.txt records elapsed time and RSS.
Do not drop this worktree or start a second generation of these requests while
the batch is running. The source patch and hashes are retained on the PVC.

## Exact next step

Poll generate.log, generate.rc and gen/*/gen.json in the raw directory.
When the first object is generated, run:
python3 /workspaces/kprog-raw/atrlimit19/package.py first /workspaces/kprog-raw/atrlimit19/first.tsv gen
Transfer first-input.tar.gz through bws.sh to the laptop, then use Windows
OpenSSH scp.exe to spark1:/home/yunwei37/kprog-verify/atrlimit19/.
Extract into that directory's ws/, and start its ws/kprog-raw/atrlimit19/load.py
with arguments first gen using setsid nohup. The driver boots the existing
arm64 KVM image, loads this request once, and packages first-result.tar.gz.
Fetch results back to the raw directory through the laptop and bws.sh.
The prepared second.tsv contains post-JKA8lH and post-1Pr8DN; package and load
it as phase second after generation completes. Keep at most two generation
or load processes active. Start diagnosis with vlog.py summaries and a short
refusing-instruction excerpt. Land only on gain with no accepted request lost.
If generation or loads show no gain, retain results, drop the worktree and
commit the completed receipt. No P-side cause is established for this pair.
