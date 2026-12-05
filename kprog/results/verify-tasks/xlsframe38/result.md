Task xlsframe39 completed the xlsframe38 measured-cause receipt. Tracee named cohort: 0 accepted / 1 refused -> 0 accepted / 1 refused. Production commits and landings: zero. New generations and loads this turn: zero.

Retained experimental results: local tags 508-byte entry / 544-byte chain, refused B185127 after 8720 instructions; separate byte tags 446 / 480, refused B956 after 467; packed tags 464 / 512, refused B74016 after 2542. All three have indexed verdicts, distinct-object comparisons and closed claims. Verification-tool commit: b68d50e0c6f087561735bcef4e768ee779442424. MIR source: 319e44c1fe761d51f2c91a1fc41f5b74979a23fc. Raw data: /workspaces/kprog-raw/xlsframe38/.

Measured cause: packed B73999 reloads a tag from scalar-map storage; masking leaves 0..255, permitting tag 4 while its associated payload retains a map-pointer type at B74015. The packing experiment covers seven local byte cells but misses this required tag reload.

Exact next step: trace B73999 to its MIR spill component and extend tag-use dataflow to preserve that tag with its reaching stores, then compute a faithful <=512-byte layout. Integrate a successful transformation into frame_allocation before full gen.py generation, comparison and a first load of changed B. No request acceptance or production change is claimed here.

The existing clean xlsframe38 task worktree was saved and dropped; five rebuildable MIR scratch files were removed after final MIR archives were retained. No background jobs remain. Blocker: remaining tag/payload type correlation. See README.md and observations.json for exact verdict identities and instruction evidence.
