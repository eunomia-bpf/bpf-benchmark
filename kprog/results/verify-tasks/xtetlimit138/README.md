# Tetragon full-run regional analysis

xtetlimit138: retained-candidate full-run diagnostic launched; native loop bound recorded.

Saved production commit (not landed):
93bb9e82f2 Recover retained lowering for full-run regional analysis.
All eight production files are byte-identical to saved 48fdbf2649. No new lowering transformation, regeneration, ordinary load, or indexed verdict was made. The retained B remains refused after 16,777,217 processed instructions at B22589/P0x20c6; frame 496 B.

Native P itself selects min(DWORD count,4) iterations. P0x1639 loads count; P0x1650/1653/1658 cap it at four; P0x1679/167b skip zero; P0x16ae..16b7 compute the capped last index; P0x16d5 forms a 4..16-byte bound; P0x16dd initializes RBX=0; P0x1d34 adds four and P0x1d38/1d3b terminate at that bound. Exact instructions are in native-loop-evidence.json. The source sets this four-element maximum.

Focused checks pass: 14 CFG guards, 500 CFG model cases, 2,048 representation comparisons, 128 exact lane assignments; eight native-count boundary values reconstructed. A provisional next change is the redundant lane-index mask at B21575 associated with P0x1d30: its existing proof requires RBX in {0,4,8,12}. It would remove one instruction visit per B21575 visit. The completed full-run histogram must supply the count and confirm this targets the leading native region before implementation.

Diagnostic PID 699637, started 2026-12-07T00:08:31Z; expected completion approximately 00:16Z. It loads the retained post-13aOPX B once solely for the permitted full-run diagnostic; its existing indexed refusal is unchanged. One 16 GiB guest, CPUs 12-15, unchanged kernel/checker, outside the generation memory limit. Outputs /workspaces/kprog-raw/xtetlimit138/diagnostic/{visits.tsv,full-state.log.gz,verdicts,exit,analyze.exit,histogram.json,regions.json,finished.utc}. The runner compresses the full state capture. No other background jobs.

Counts: Tetragon retained landed acceptance 0/14 -> 0/14, named representatives 0/2 -> 0/2. BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0 named requests. No gain, no generation of the other twelve, no landing.

Worktree saved and removed: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit138-20261207T001219Z. Raw evidence is retained on /workspaces. This session ends with only the diagnostic running.

Exact next step: inspect diagnostic/{exit,analyze.exit,finished.utc}; repair only analysis if necessary. Run python3 /workspaces/kprog-raw/xtetlimit138/compare.py to record the three leading mapped 64-byte and 256-byte P regions, their shares versus xtetlimit131, and the exact B21575 intended visit reduction. Summarize the checker log using coordinator/tools/vlog.py. Do not repeat this diagnostic or an ordinary load of retained B. In a fresh wt.sh worktree recover 93bb9e82f2, then select a change targeting the largest measured native region, preserving P's own iteration count, scalar/map-value recovery and <=512-byte frame. Generate both still-refused representatives, compare against retained 48fdbf2649 B with bsame.py, claim each changed B, load only reserved once, add each verdict. A named gain enables the other twelve and landing.

Blocker: retained B reaches the processing limit; regional comparison awaits the running diagnostic. No external blocker.
