# Exact next step

Final generation is running: wrapper PID 84777; expected completion about 2026-12-05T18:24:26.051019+00:00 (estimate). The worktree /var/tmp/kprog-worktrees/kprog-cparm10 is retained at 86c2598cd6. It was created during this session and remains inside its three-hour lifetime. No Spark guest, upload server, verdict claim or load is pending. Named Tracee accepted/refused remains 0/1 -> 0/1.

Read /workspaces/kprog-raw/cparm10/final-generate.rc and final-gen/*/gen.json. Generation has the 6 GiB limit only inside its generation subshell. Keep guest loads outside it. The final generation should emit the same existing four-byte counter reconstruction as first-generated-source.c.gz.

Run python3 /workspaces/kprog-raw/cparm10/compare.py. It compares the final-gen object with the most recent retained object through bsame.py, records frame sizes and constructs the request context. Stop before a load on same or retained lookup. For a changed object without a verdict run package.py, which claims through vindex.py and stops on retained/reserved results. Then start server.py (port 19480) and use Windows OpenSSH to Spark1 to fetch load.py from the Workspace HTTP address and run it in the background. The prepared worker uses the existing aregen guest path, four GiB guest RAM and one program. collect.py indexes the uploaded verdict and releases the claim. Record every PID before ending if that step remains running.

If the named request gains, land with wt.sh land cparm10, then commit the updated receipt with csub/commit.sh. Otherwise retain its new verdict and drop the worktree with wt.sh drop cparm10. No production commit has landed yet. Current candidate commits: fffab774a8, f174725fa1, 86c2598cd6; final diff is the saved binding/fill restoration adapted to current master.

Measured-cause files: instruction-evidence.json in this receipt; /workspaces/kprog-raw/cparm10/{parent-state-evidence.json,measure.py,source-map.json,first-generated-source.c.gz,candidate-comparison.json}. B15013 maps fp-296 to P0x377c; the immediate tag load at B15063 is constant. Current master handles that subtraction in its existing early emitter; no additional late rewrite remains.
