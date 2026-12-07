atetframe244: whole-run counters for post-JJoagQ

One whole-run diagnostic is queued through spark1 relay; launch acknowledgment and archive are pending.
Production changes: zero; production commits and landing: none. Retained B at fc544ce3c9339fdd8dfb99e28fe6af62183748fd remains refused at 16,777,217 processed instructions, stack 400 bytes, last B40994 / P0x191c. Verification source c65d03ba6587a59916d4e33853e8757c12664b10. No generation, ordinary new load or index claim was issued.

The three whole-run regions and incoming-state comparison await that capture. No compiler change has been selected.

Observer setup: unchanged retained B, checker and kernel; identity assertions precede the diagnostic. A 16 GiB KVM guest uses the direct do_check+0xa4 processing-loop observer. Its event name comes from one shared setting. Collection records failed setup separately; event-removal failure is recorded after the syscall and trace statistics. Coverage requires all 16,777,217 visits, sequence 0..16,777,216, zero gaps and zero trace overruns/dropped events. Counts cover 55,966 instruction slots, including zero-visit slots. Incoming states are compared only where present in the retained rotating tail; their coverage is stated in the evidence.

Local validation: C compilation, observer synthetic counters at B3/B43181, guest shell syntax, all three HTTP inputs and exact B40994/P0x191c source mapping passed. Durable source-map.json permits analysis without the predecessor's compiler scratch.

Counts before -> after: named Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Application totals remain with the coordinator census; no census ran.

Background: transfer server PID 901507; collector PID 904630. Remote PID is returned in spark-relay/res/atetframe244-1.out and stored at /home/yunwei37/kprog-verify/atetframe244/worker.pid; remote worker.log and guest.pid stay there. Expected output /workspaces/kprog-raw/atetframe244/atetframe244-diagnostic-result.tar.gz; expected finish 5-15 minutes after relay launch. The finite collector runs for 20 minutes after startup, analyzes an arriving archive once, commits the collection receipt, and stops only this task's transfer server. It records a timeout if no archive arrives. No task worktree exists.

Exact next step: Read spark-relay/res/atetframe244-{1,2}.{rc,out} and /workspaces/kprog-raw/atetframe244/collector.done. If the archive has arrived, use the prepared analyzer once (analysis.exit records whether it ran). If capture is running, resume collection without launching another diagnostic. After complete coverage, implement a source-proven reduction in its largest measured region in a fresh current-master wt.sh worktree from the fc544ce3c9 candidate chain; preserve P semantics and <=512-byte frames, regenerate only post-JJoagQ, bsame, claim/load/add each changed B once, then land a named gain.

Current constraint: no whole-run output yet, so choosing a production change depends on collection. Raw outputs and scripts: /workspaces/kprog-raw/atetframe244/. Relay state and PIDs: handoff-state.json. No performance or paper work was performed.
