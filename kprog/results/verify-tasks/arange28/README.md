# arm64 range continuation

Tracee post-DtnFwf: accepted/refused 0/1 before, 0/1 after. Candidate 52953c67e926441807687725a36bd207fb5e0252 reached B28028, P0x283c, processing 16777217 instructions with a 360 B frame. Candidate efd9b7b97bc960384c18a06b7ec622ee91c62780 reached B23927 and the same processing count with a 424 B frame. Both distinct B were loaded once. The second observation was recovered from result2.b64 and added to the shared verdict index without reloading.

Tag isolation: 9301760 cases; copy differential: 98304 cases. Production candidates remain saved and unlanded. Raw logs, exact B and manifests: /workspaces/kprog-raw/arange28/. Verification binary SHA256: 3f6f5697d60044a7aeefc7112d588ad3683fb0194050c7e54616c12ef18c7b8c.

Next: arange29 applies the saved candidates, maps B23927 to P and reduces carried checker state while preserving P semantics. No semantic failure in P has been established.
