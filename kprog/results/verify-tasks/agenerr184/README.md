Tracee post-xKDiTz: candidate 9674a6d70a diagnostic

B at 9674a6d70a380a33d7fcba27d1588723a920f3e0 was refused at B43295 / P0x3d4c after 16,777,217 processed instructions. The rounded call chain is 448 bytes. B at 59b868bcba was refused at B42283 / P0x3e18 after 16,777,217 instructions. The agenerr183 verdict remains indexed; this task makes no repeated ordinary load.

The single permitted diagnostic is collected. Its three heaviest copy heads are B41164 / P0x3c8c (98 call records), B42084 / P0x3da8 (89 call records), B40245 / P0x3b70 (82 call records). The exact within-reference values and comparison with agenerr183/narrowing-evidence.json are retained in narrowing-evidence.json.

NEXT: Use the differing native values in narrowing-evidence.json to choose the next faithful value representation. Restore candidate 9674a6d70a in a new task worktree, preserve current master changes, implement the measured change, run the focused semantic tests, generate only post-xKDiTz, compare with bsame.py, record frames, and claim/load a changed B once. Land only on a named gain.
Background jobs: collection complete; transfer server stopped.
Blockers: the candidate remains refused at the processing limit.

Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Other applications retain their recorded verdicts; none generated or loaded.
