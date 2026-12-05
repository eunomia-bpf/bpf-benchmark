# Tracee post-rLjXt6 diagnostic capture

Named arm64 Tracee request: accepted/refused 0/1 before, 0/1 after. No production change or new indexed verdict.

Restored the cparm5 candidate in the cparm6 task worktree at e8b577aa37. The restored patch contains 21 additions and 12 deletions across the two lowering headers and freeze authorization rows. Saved and removed that worktree at /workspaces/kprog-raw/worktrees-saved/kprog-cparm6-20261205T164318Z while diagnostic work continues.

The retained candidate source is 1ca291c356fa27a2844004fca17f649d91081f98. Its indexed standard load refused at B8892 after 16,777,217 processed instructions, mapping to P 0x2018, ldr x14, [x13, #8]. Its combined rounded frame chain remains 448 bytes. That index is a processing boundary; the state-growth cause awaits the diagnostic histogram.

Started one diagnostic capture for that B on Spark1 with the existing agenerr21/cparm4 logger and the cparm5 guest inputs. The runner validates the package file hashes before booting; capture-manifest.json records the B hash and the 19,848-instruction main section. No standard reload or verdict-index claim was made. Generation limits are absent from this guest load.

Raw scripts and output are under /workspaces/kprog-raw/cparm6/. diagnose.py uses the rotating logger, compresses full-state.log, and uploads cparm6-diagnostic-result.tar.gz. server.py starts postprocess.py automatically after upload. analyze.py retains instruction counts and up to 80 distinct state samples per hotspot; map_b.py maps B using the retained candidate BTF and generated-source.c.gz. postprocess.py writes analysis-summary.json, source-map.json and analysis.done, then stops the upload server.

The guest booted and received its diagnostic command. Runner and guest launch were active at inspection; the archive and measured histogram were not yet present. jobs.json records the running PIDs and expected finish estimate. The exact continuation is in result.md.
