arange168: typed object-boundary candidate committed; generation and first-load pipeline active.
Production candidates, unlanded:
a9775ae086 Continue typed source-region boundary lowering on current sources (restores d49293c65a; 353 additions including fixture/freeze rows).
404502747b Give reconstructed register aliases typed boundary objects (restores d3fa85d3f3; 35 additions,5 deletions including fixture/freeze rows).
0cf88781c9 Use MemorySSA value numbering after arm64 region inlining (restores9dbf5f49e3;13 additions including fixture/freeze rows).
3450bfe859 Reference individual typed objects across source regions (production9 additions/9 deletions; fixture3 additions).
Fixture:4096 native executions match; BTF,one entry,one stack map retained.
Predecessor9dbf5f49e3: post-3JT6pR4265.3s/6029288KiB and post-7d0EC64246.8s/6028336KiB ended with LLVM out-of-memory in Greedy Register Allocator. post-fSeJSO3582.4s/6253540KiB and post-pzCbRM3212.5s/6259828KiB ended with Python MemoryError. No B produced; no comparison/claim/load. Zero remote worker expected, jobs=[]; collector1399676 stopped. arange167 saved/dropped11:57:27Z.
Whole-function O2:254.9/251.3/95.2/88.0s respectively. Largest pass-event intervals63.515/63.047/17.685/16.872s after LazyValueAnalysis, not exclusive pass timings.
Largest ordered-MIR objects for post-fSeJSO/post-pzCbRM:1536B(id414),216B(id411),88B(id413),16B(id412). stackSize=0 before final layout; final entry frames unavailable. Earlier c605af121e keeps entry2104B,B1/R10-1808 refusal after2 processed.
Counts before->current: named Tetragon0/4->0/4; supplied Tetragon cohort0/17->0/17; supplied Tracee cohort1/6->1/6; supplied arm64264/349->264/349. No landing or new census line.
Candidate3450bfe859 passes separate typed object addresses rather than one aggregate's embedded fields. Source P semantics and stock checker unchanged. All four named requests lacked retained acceptance before generation.
Active PIDs:generation1501002,observer1501003,collector1501004(port19968),postprocessing1501005. Raw:/workspaces/kprog-raw/arange168/. Source/verify identities:source.json. At most3 generation processes on CPUs8-19,6GiB each;16GiB guest loads outside generation limits.
The scripts generate with the task source, compare with bsame.py, claim changed B once, relay only reserved B, collect logs, and add first verdicts. Do not rerun prepare.py or claim packaged B.
Transfer address10.42.1.20:19968; fresh remote directory/home/yunwei37/kprog-verify/arange168-load; relay arange168-2/3 submitted only after generation when jobs exist.
Expected finish about13:55Z based on predecessor; initial generation deadlines13:59Z; fourth request starts when a slot frees. Continue by14:20Z regardless. Worktree/var/tmp/kprog-worktrees/kprog-arange168 created11:57Z; target14:27Z,hard TTL14:57Z.
Exact next step:read generation.rc,pipeline-state.json,after-generation.log,candidate-comparison.json,profiles,machine headers and collected *-verdicts.json once. Summarize checker logs via vlog.py; resolve busy by lookup only. Land wt.sh land arange168 on named gain and record census line; otherwise record measured frame/pass cause and save/drop. Stop collector1501004 after all collection and remote worker.done; jobs=[] means no remote worker expected.
Blocker:new generation and first-verdict pipeline are running; candidate final frames unavailable.
Receipt:kprog/results/verify-tasks/arange168/README.md,predecessor-summary.json,predecessor-stage-evidence.json,predecessor-instruction-evidence.json,fixture.log,source.json,result.md.
