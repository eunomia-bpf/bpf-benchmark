# arange146 residual-copy verdicts and instruction counters

Collected all three first-load verdicts at 8f244f9015: post-3JT6pR, post-7d0EC6 and post-fSeJSO reached 16777217 processed instructions. post-pzCbRM retains the matching indexed refusal. Recovered post-7d0EC6 at c4f3234352 also reached that processing bound. Exact source mappings identify B17531/P0x944 and B36109/P0x16d4. No production change landed.

A single observation-only diagnostic is queued to count every processing-loop visit for post-fSeJSO at 8f244f9015. Its completion checks compare the full instruction count and successive processing counters with tracing overrun statistics. `diagnostic-job.tar.gz` retains its sources, mapper input and synthetic parser check; `collected-evidence.tar.gz` retains the prior verdict logs and artifact identities. `result.md` names background jobs, paths and the next measured transformation step.
