from pathlib import Path
import json,subprocess,shutil,datetime,gzip
R=Path('/workspaces/kprog-raw/atetframe186');receipt=Path('/workspaces/repository/kprog/results/verify-tasks/atetframe186');dest=Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/atetframe186/result.md')
receipt.mkdir(parents=True,exist_ok=True)
d=json.loads((R/'evidence.json').read_text());summary=json.loads((R/'analysis-summary.json').read_text());d['analysis_complete_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();d['diagnostic_archive']=str(R/'atetframe186-diagnostic-result.tar.gz');d['diagnostic_loads']=1
focus=[v for v in summary['hotspots'] if v['source'].get('pc') in (0x1918,0x191c,0x1920,0x1924)]
lines=['# Paired stack-restore state capture','',f"Request post-JJoagQ at source {d['source_commit']} remains refused at B116558 / P0x1918 after 16,777,217 processed instructions, with a 416-byte frame. The prior finalizer completed and saved its worktree. The kprog/verify source was {d['verify_commit']}.",'',f"One separate logging-only diagnostic used the retained B under the standard checker in a 16 GiB arm64 guest on spark1. The logging arguments alone were changed. Captured instruction visits: {summary['captured_instruction_visits']}; distinct instructions: {summary['distinct_instructions']}; visits mapped to P0x1918-P0x1924: {summary['focus_instruction_visits']}. The diagnostic keeps the indexed verdict unchanged.",'']
for v in focus[:5]:
 vals='; '.join(k+'='+', '.join(x[:140] for x in vs[:8]) for k,vs in v['differing'].items())
 lines.append(f"Measured B{v['B']} / P{hex(v['source']['pc'])}: {v['visits']} visits; {v['instruction']}. Differing captured state fields: {vals or 'none in the sampled states'}. BTF source: {v['source']['source']}")
lines+=['',f"Full captured buffer and archive remain at {R}/; histogram.json retains sampled state classes and analysis-summary.json retains their instruction mappings. Named-request retained acceptance counts: Tetragon 0/1 before and 0/1 after; BCC, Cilium, Katran, OTel and Tracee each 0/0 before and after. Application totals remain with the coordinator census. Zero new generation or indexed-verdict loads were performed.",'','Exact next step: create a task worktree, restore saved source 8fbcedb05c57564f4429ced59f1fa094930704cd, and implement a source-preserving lowering reduction at the measured paired-restore state classes in analysis-summary.json. Preserve value, tag, payload, and independent environment-read order and the 512-byte frame bound. Generate post-JJoagQ, compare with its retained B using bsame.py, and load a changed reserved B once through vindex. Land when this named request gains. The other fourteen Tetragon requests follow acceptance. No production change is landed by this diagnostic step.','',f"Completed at {d['analysis_complete_utc']}. Capture and analysis are complete; the local transfer server is stopped by the finalizer. No capture or generation remains pending."]
text='\n'.join(lines)+'\n';(R/'result.md').write_text(text);dest.write_text(text);(receipt/'README.md').write_text(text);(receipt/'result.md').write_text(text)
(R/'evidence.json').write_text(json.dumps(d,indent=2)+'\n')
for name in ['evidence.json','analysis-summary.json','histogram.json','diagnose.py','state_log.c','analyze.py','finalize.py']:
 shutil.copy2(R/name,receipt/name)
shutil.copy2(R/'diagnostic/identity.json',receipt/'diagnostic-identity.json')
with (R/'diagnostic/guest.log').open('rb') as f,gzip.open(receipt/'diagnostic-guest.log.gz','wb') as g:shutil.copyfileobj(f,g)
paths=[str(p.relative_to('/workspaces/repository')) for p in receipt.iterdir() if p.is_file()]
message=R/'completion-message.txt';message.write_text('Record paired arm64 stack-restore state classes\n')
subprocess.run(['/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh','atetframe186',str(message),*paths],check=True,stdin=subprocess.DEVNULL)
(R/'finalizer.done').write_text('complete\n')
