# Arm64 Tracee read-assembly candidate: two completed loads

Generation base: 30640b4b47e7cc82609c06b7229a43f1b116558f with candidate.patch from atrlimit20.
Generation and guest verification driver: c6db3ef927932077af2c9cbe7b9507c483d222f9.
Raw records: /workspaces/kprog-raw/atrlimit21/. Production changes landed: zero.

| Application | Scope | Before accepted | After accepted |
|---|---|---:|---:|
| Tracee | post-BYpc61 and post-JKA8lH, newly generated B | 0/2 | 0/2 |
| Tracee | post-1Pr8DN, retained atrlimit20 verdict | 1/1 | 1/1 |
| Tracee | five-request exploration-limit group | 1/5 | 1/5 |

Other applications were untested. Application census and timing did not run.

| Request | Before refusal B | New refusal B | Processed instructions | Stack bytes |
|---|---:|---:|---:|---:|
| post-BYpc61 | 120363 | 121876 | 16777217 | 448 |
| post-JKA8lH | 120363 | 121876 | 16777217 | 448 |

Both new objects differ from their retained atrlimit14 B under bsame.py.
Each new object was loaded once on spark-9773. Both checker logs report
BPF program is too large, max_states_per_insn 16, total_states 881736,
peak_states 3071. The prior pair's logs each record 16777217 processed
instructions and stack 440. The full new compressed logs, one-line summaries,
short refusal excerpts and guest identities accompany this receipt.
Both guests shut down after their respective loads.

## Generation and memory

One compiler ran at a time without an address-space limit. post-BYpc61
completed in 485.7 seconds; post-JKA8lH in 493.3 seconds. Both gen.json files
and the driver's final summary report generated, with zero generation errors.
The aggregate sampled RSS peak was 6343292 KiB. Minimum MemAvailable was
97767024 KiB. The monitor's 10-GiB available-memory stop did not trigger.
The launcher started on CPUs 18-19; its running processes were moved to the
assigned CPUs 8-19 without restarting. Editing the launcher file while Bash
was reading it broke its final status assignment. It wrote an empty status
file and an exit numeric-argument error after both objects completed.
wrapper-status.txt and generate.log retain this wrapper error separately.
Generation was not repeated.

## Refusal evidence and continuation

post-BYpc61-refusal.txt and post-JKA8lH-refusal.txt retain the register states
and nearby branches. B121861 reloads the path offset in 11705..15798;
B121862 subtracts one; B121864 masks with 32767; B121869 stores '/';
B121873 stores a zero byte at map offset 16383. The log reaches B121876
at the instruction limit. The preceding path includes private-tag values
0x6060b and 0xb0000000000, then a backedge B122413 to B71089.
post-BYpc61-source-lines.tsv maps the generated operations through BTF line
information to C16273..16294. post-BYpc61-proof-instructions.txt records
the retained proof object's P0x4cd0..0x4cec subtraction, mask, stores and
conditional branch. Those offsets are in trusted_arm64.proof.o, whose
layout differs from the original input request.native.o.

The candidate preserves private stack tags across read assembly, makes empty
address opacity pure, and classifies bpf_task_pt_regs as nonaliasing the private
arena. Its design basis remains compilation pipeline step 2: specialize the
faithful interpreter to P, compile B and submit B to the stock verifier.
The candidate gained zero accepted programs and was saved without landing.
The task worktree is dropped after these loads. Raw B and proof objects stay
under gen/. No P-side classification was established.

Next: start from candidate.patch, both refusal excerpts, the BTF source-line
mapping and the retained proof object. Diagnose the private-tag state joins
around B122382..122413 -> B71089 alongside the native path-buffer update.
Determine which remaining distinctions arise in translation and which arise
in P's bounded path/copy loops. Keep these new B verdicts; load only a changed
B from a further candidate. Check the accepted post-1Pr8DN control before
landing a gain. Memory no longer blocks compiling this candidate; the two
stock-verifier exploration-limit refusals remain.
