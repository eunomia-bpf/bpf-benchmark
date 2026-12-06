# Joint frame-restore candidate verdicts

Candidate `0ea653a4fb1c1bf2ad596c53fb121a6c0e29c580` produced changed bytecode for both representatives. Request `post-13aOPX` was refused at B30564 after 16,777,217 processed instructions with a 504-byte frame. Request `post-1O5BCt` reused the indexed refusal. Tetragon retained landed acceptances remain 0/14 before and after this step. Other applications were untouched.

`instruction-evidence.json` maps B30564 directly to P0x1d30 and maps all six requested frame-restore sites. The matching procedure verifies 2,775 local generated-source records and retains 63 unmatched records. `verify-identity.json` records the source, launcher and checker identities. Both comparison files and both claim records are retained.

The single state-log diagnostic is running as PID 105265 from 2026-12-06T17:02:15Z, with expected finish about 17:12Z. Raw output stays in `/workspaces/kprog-raw/xtetlimit118/`. Its scripts aggregate captured visits per native site over P0x1d00-P0x2400, distinguish direct and preceding-record attribution, preserve terminal totals, and compress the capture. See `result.md` for exact outputs and continuation.
