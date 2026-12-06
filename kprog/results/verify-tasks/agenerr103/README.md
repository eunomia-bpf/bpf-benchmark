Tracee named cohort: 2/3 accepted; post-xKDiTz: 0/1 before this candidate. The retained B at f495167f066accbccb08b1d30c40fe029f64e89a remains refused after 3,256,768 processed instructions, first refusal B2952. The recorded load was read once with vlog.py; this task made no repeat claim or load of it.

B2952 maps through its debug line 70238 to P0x5048, the modeled return. P0x8 saves X30 at SP+208 with SP=-288, private stack word 26; P0x5040 restores it. At B2244 the saved tag lies in 0..10; the path at B2251 chooses zero, B2254 materializes scalar tag 0, and B2950-2951 see raw LR 0 and tag 0 instead of RETURN=10. This observation identifies the modeled return refusal, and does not establish a native semantic failure.

The candidate restores f495167f06's source-proven byte-copy plan and stores slot 26 in an independent physical tag word. This separates its field from copy-field updates. Reads and writes use the same mapping, partial stores retain their clearing rules, and return-target checks remain. A native layout test compared 307,200 updates across 512 capacities and 13 tag values with an independent tag array. The production BPF macro operations compile. The predecessor's positive and negative byte-copy plan checks are run against this candidate.

Generation uses the task worktree source and 6 GiB for the named request only. The following comparison and indexed load keep every retained verdict with its original B. Logs and executable identity records remain in /workspaces/kprog-raw/agenerr103/.

B at 8484f02b56753d1d219b9c0430cfa3c3ca9417b4: refused; processed=4589484; first refusal=B2949. Comparison: different: rel .relkprobe/trusted sec kprobe/trusted; claim exit=1; mode=one-changed-B-load. Verification source: 8484f02b56753d1d219b9c0430cfa3c3ca9417b4. Tracee 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1.

Next: Restore candidate 8484f02b56753d1d219b9c0430cfa3c3ca9417b4, map refusal B2949 to P and inspect its measured source facts; preserve this verdict and generate only a changed B. No duplicate ordinary load or second capture of the retained B.
