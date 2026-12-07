atetframe271: preserve the explicit native comparison cap.

Production candidate 30345d3cfab4b77abd9421f4692c0ca93508de2d — Expose the native compare length cap as an unsigned minimum.
Retain b6a711aa02 native helper release and return-dependency source. P0x1b34 compares a zero-based counter with X10 and the source cap; the full-width unsigned minimum with 100 is selected before narrowing. Original accesses, exits, counter and NZCV updates stay in order. Eight focused tests passed.
Prior B at b6a711aa02: refused at B60089, P0x1b34 numeric iterator; processed 8909355; frame 416 B; jump sequence limit 65537.
Stage: load submitted; verdict: pending; action: pending.
Measured candidate result: {}
Named counts before -> after: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel, Tracee each 0/0 -> 0/0.
Verification commit: see generation identity or retained index record.
Raw output: /workspaces/kprog-raw/atetframe271/.
Exact next step: Read pipeline-state.json and pipeline.error if present; finish the outstanding step under its existing claim without repeating a completed load. Pipeline PID 1184431; transfer-server PID 1184445. Expected output /workspaces/kprog-raw/atetframe271/atetframe271-001-result.tar.gz, normally within 25 minutes of 2026-12-07T05:29Z. Detached pipeline collects and indexes the first verdict, measures its location, lands on acceptance or saves and drops on refusal, then commits the receipt.
