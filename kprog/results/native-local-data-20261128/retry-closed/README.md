The frozen six-app retry on image `4ac11a36f634` closed successfully at
2026-11-28T22:44:29Z. All cases return 0, all application files report `ok`,
and all native-load failures are zero. The final work ledger is
`../retry-final-20261128T2245Z.json`; the original failed shutdown check remains
separately preserved under `../tracee-shutdown/`.

The three bounded archive parts retain every closed retry case, observer
output, controller and parent log. `archive-files.txt` lists all 6,469 members.
Streaming decompression followed by `tar -df -` compared them directly against
their originals and returned 0. `archive-verification.json` records sizes and
that comparison. Exact duplicate retirement follows publication and comparison
of the published archive bytes against Git.
