from pathlib import Path
import subprocess,json,datetime,time,shutil,traceback
R=Path('/workspaces/kprog-raw/xlsframe110');D=R/'diagnostic';P=Path('/workspaces/repository/kprog/results/verify-tasks/xlsframe110');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
def run(args,log):
 with (R/log).open('w') as out:return subprocess.run(args,stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT).returncode
try:
 while not (D/'exit').exists():time.sleep(5)
 # The driver writes exit before compressing its capture.
 while (D/'full-state.log').exists():time.sleep(5)
 rc=int((D/'exit').read_text());assert rc==0, f'diagnostic driver exit {rc}'
 assert (D/'full-state.log.gz').exists(),'capture missing'
 rc=run(['python3',str(D/'analyze.py')],'analyze.log');(D/'analyze.exit').write_text(str(rc)+'\n');assert rc==0,f'analyzer exit {rc}'
 logs=list((D/'verdicts').glob('*.log*'));assert len(logs)==1, f'verdict logs {len(logs)}'
 assert run(['python3',str(C/'tools/vlog.py'),str(logs[0])],'vlog.txt')==0
 j=json.loads((D/'grouped-visits.json').read_text());reg=next(x for x in j['regions'] if x['call']['P']=='0x1654')
 loops=j['named_region_native_loops'];edges=j['named_region_backward_edges'];incoming=j['incoming_states']
 report=dict(request='post-LSEu4v',source_commit=j['source_commit'],indexed_verdict='refused',diagnostic_only=True,target_visits=j['target_visits'],region=reg,loop_heads=loops,backward_edges=edges,incoming_states=incoming,scope=j['scope'],counter_read_failures=j['read_failures'],counter_out_of_range=j['out_of_range'])
 (R/'measured-region.json').write_text(json.dumps(report,indent=2)+'\n')
 text=f'''Tracee post-LSEu4v: before 0/1 accepted; after on landed source 0/1 accepted. Recorded x86 baseline 299/385; application totals belong to the census.
B at 66f6bfbcb9b9c0e2952abde7be6fd03b232280ed keeps its indexed refusal: 16,777,217 processed instructions, stop B291446, frame 504 B, rounded chain 512 B. B291446 reads frame offset -376 during native P0x4513, add rdx,0x48. That stop does not establish the cause of the search growth.
Source attribution matches 20,238 generated-source BTF rows at their recorded line and 683 by exact text within 32 lines with one native origin; zero generated-source rows remain unmatched. The reconstructed C hash and retained preprocessed frontend hash describe different products.
One diagnostic of this retained B completed. Whole-run counters record {j['target_visits']:,} target visits; the P0x1654 region has {reg['visits']:,} visits ({100*reg['visits']/j['target_visits']:.3f}%). The region has {len(loops)} native CFG loop heads; {len(edges)} lowered backward edges and {len(incoming)} selected incoming-state sites are recorded in measured-region.json. Incoming-state samples cover explicit arrivals in the rotating suffix; counters cover the whole check. Kernel read failures {j['read_failures']}; out-of-range counters {j['out_of_range']}. The indexed verdict is unchanged.
Zero new generations, comparisons, claims or ordinary verdict loads. No new production change or landing. The source-attribution worktree was saved and removed; reconstructed C was removed after mapping. Raw diagnostic output remains under {D}.
Exact next step: read measured-region.json, select the measured P0x1654 lowering with its incoming interval and saved-cell differences, restore candidate 66f6bfbcb9 in a fresh wt.sh worktree, and implement that bounded semantics-preserving change. Run focused checks, generate only post-LSEu4v, check rounded chain <=512 B, compare with xlsframe109 retained B using bsame.py, then claim and load each changed unindexed B once. Land only when this named request gains.
Blocker: no landed acceptance gain; a new lowering change remains. Background: diagnostic and analysis finished.
'''
 for name in ['grouped-visits.json','diagnostic-summary.json','instruction-counts.json'] :shutil.copyfile(D/name,P/name)
 for name in ['measured-region.json','vlog.txt']:shutil.copyfile(R/name,P/name)
 paths=[str(x.relative_to('/workspaces/repository')) for x in P.iterdir() if x.is_file()]
 for f in [R/'result.md',P/'README.md',C/'cx/xlsframe110/result.md']:f.write_text(text)
 (R/'receipt-final-message.txt').write_text('Record measured lowering region for post-LSEu4v\n')
 assert run(['bash',str(C/'csub/commit.sh'),'xlsframe110',str(R/'receipt-final-message.txt'),*paths],'receipt-final.log')==0,'receipt commit failed'
 (R/'finish.exit').write_text('0\n')
except Exception:
 (R/'finish-error.txt').write_text(traceback.format_exc());(R/'finish.exit').write_text('1\n');raise
