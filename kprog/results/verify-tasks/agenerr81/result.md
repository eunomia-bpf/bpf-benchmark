Production: none landed; candidate 0a729cae70 restored for source mapping, then saved/dropped.
Tracee named cohort 2/3 -> 2/3; requested post-xKDiTz 0/1 -> 0/1.
One diagnostic completed on retained B; indexed refusal unchanged; no ordinary load, generation or claim.
Captured tail: 631,185 visits / 10,028 instructions. Hottest blocks B20544-B20559: 6,930 (P+0x3ab4), B20560-B20575: 6,444 (P+0x3ac4).
B21993-B22007 captured and mapped; B21993 has full unsigned 32-bit rejoin range; B22005 has 75 visits. Source rows: 3,950 matches, zero mismatches.
No background jobs remain. Raw: /workspaces/kprog-raw/agenerr81/; histogram.json and analysis-summary.json contain the evidence.
Exact next step: Create the next task worktree and restore candidate 0a729cae70. Simplify the measured recurrent word-subtraction lowering at P+0x3ac4 and P+0x3f34: preserve the unsigned modulo-32 subtraction and zero-extended architectural write directly, removing the volatile halfword split/rejoin. Preserve flags and all runtime outcomes. Regenerate post-xKDiTz only; compare against agenerr79 retained B with bsame.py, use vindex claim, load only a different reserved B once, record its verdict, and land on a named-request gain. The histogram and normalized state samples are in /workspaces/kprog-raw/agenerr81/histogram.json and analysis-summary.json.
Blocker: processing-limit refusal remains; no operational blocker.
