atetframe244: whole-run counters for post-JJoagQ

Full-run counters collected.
Production changes: zero; production commits and landing: none. Retained B at fc544ce3c9339fdd8dfb99e28fe6af62183748fd remains refused at 16,777,217 processed instructions, stack 400 bytes, last B40994 / P0x191c. Verification source c65d03ba6587a59916d4e33853e8757c12664b10. No generation, ordinary new load or index claim was issued.

P0x1928: 2421720 visits; leading sites B42328=8648 (0 retained-tail incoming states), B42330=8648 (0 retained-tail incoming states), B42331=8648 (0 retained-tail incoming states)
P0x1900: 2114819 visits; leading sites B40281=19353 (177 retained-tail incoming states), B40282=12108 (0 retained-tail incoming states), B40283=12108 (0 retained-tail incoming states)
P0x1918: 1918653 visits; leading sites B40538=8649 (0 retained-tail incoming states), B40539=8649 (0 retained-tail incoming states), B40540=8649 (0 retained-tail incoming states)

Observer setup: unchanged retained B, checker and kernel; identity assertions precede the diagnostic. A 16 GiB KVM guest uses the direct do_check+0xa4 processing-loop observer. Its event name comes from one shared setting. Collection records failed setup separately; event-removal failure is recorded after the syscall and trace statistics. Coverage requires all 16,777,217 visits, sequence 0..16,777,216, zero gaps and zero trace overruns/dropped events. Counts cover 55,966 instruction slots, including zero-visit slots. Incoming states are compared only where present in the retained rotating tail; their coverage is stated in the evidence.

Local validation: C compilation, observer synthetic counters at B3/B43181, guest shell syntax, all three HTTP inputs and exact B40994/P0x191c source mapping passed. Durable source-map.json permits analysis without the predecessor's compiler scratch.

Counts before -> after: named Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Application totals remain with the coordinator census; no census ran.

Background: transfer server PID 901507; collector PID 904630. Remote PID is returned in spark-relay/res/atetframe244-1.out and stored at /home/yunwei37/kprog-verify/atetframe244/worker.pid; remote worker.log and guest.pid stay there. Expected output /workspaces/kprog-raw/atetframe244/atetframe244-diagnostic-result.tar.gz; expected finish 5-15 minutes after relay launch. The finite collector runs for 20 minutes after startup, analyzes an arriving archive once, commits the collection receipt, and stops only this task's transfer server. It records a timeout if no archive arrives. No task worktree exists.

Exact next step: Inspect instruction-evidence.json top_regions and their retained-tail incoming-state differences. In a fresh current-master wt.sh worktree, restore the fc544ce3c9 candidate chain, implement a source-proven reduction in the largest measured region while preserving P semantics and the <=512-byte combined frame, record freeze evidence, regenerate only post-JJoagQ, bsame against the retained object, claim/load/add each changed B once, and land only a named gain. Do not repeat this diagnostic or the retained ordinary load.

Current constraint: the compiler change and its ordinary verdict remain to be completed. Raw outputs and scripts: /workspaces/kprog-raw/atetframe244/. Relay state and PIDs: handoff-state.json. No performance or paper work was performed.
