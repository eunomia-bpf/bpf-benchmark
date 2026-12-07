Tracee post-xKDiTz: retained refusal and diagnostic handoff

Candidate 195408164f2340b77fa40740aaf9a236944ee819 was refused at B51637 / P0x48d8 (LDR X8,[X13]) after 16,777,217 processed instructions. Its rounded call chain is 448 B (424 B main section, zero-byte helper). The earlier a8e1c77233 verdict remains refused at helper return B63880, caller B35462/P0x30b0, after 16,777,217 instructions. The ordinary candidate load was summarized once with vlog.py; no claim or ordinary load was repeated.

The preceding native-value-comparison.json was read before dispatch. Its a8e1c77233 capture ranked B42488/P0x3da8 at 96 call records; values differing within a reference were fp-8,R0,fp-368,R8. The W18 candidate's own capture is the next evidence required before choosing a further value change.

The predecessor patch applied cleanly in the task worktree. Fourteen focused semantic tests passed, covering generic/map copies, remaining bounds and stack coordinates. No new production transformation was made. The task worktree was saved and dropped after these checks. Production candidate 195408164f remains unlanded.

Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Other applications retain their recorded counts; none were generated or loaded.

A single permitted diagnostic for B at 195408164f is queued via spark-relay/req/agenerr187-1.sh. It uses Spark's existing agenerr186 candidate and verification inputs. Server PID 1922414 serves the diagnostic script and accepts its archive; collector PID 1923272 analyzes it and stops that server. The predecessor server 1907819 is no longer running. Expected output in about five minutes after relay dispatch: /workspaces/kprog-raw/agenerr187/agenerr187-diagnostic-result.tar.gz, diagnostic/full-state.log.gz, histogram.json, loop-head-evidence.json, head-comparison.json, diagnostic.done (or diagnostic.error). The remote PID will be in spark-relay/res/agenerr187-1.out.

NEXT: Read diagnostic.done and loop-head-evidence.json once; compare the 195408164f heaviest head with a8e1c77233 in head-comparison.json. In a fresh task worktree, apply the saved predecessor patch and change the next measured native value, preserving accesses, flags and both exits. Generate only post-xKDiTz; compare with its retained B using bsame.py; record rounded frames; claim and load a changed B once when the chain is at most 512 B. Land only on a named-request gain. Keep all indexed verdicts.

Blocker: Spark diagnostic completion is pending. Session ends under the no-wait rule.
