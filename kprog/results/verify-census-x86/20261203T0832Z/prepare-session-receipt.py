from pathlib import Path
import subprocess,shutil,json,collections,datetime,csv
R=Path('/workspaces/kprog-raw/xcensus8');N=Path('/workspaces/kprog-raw/xcensus9');D=N/'receipt';M=Path('/workspaces/repository')
subprocess.run(['python3',str(R/'audit.py')],stdin=subprocess.DEVNULL,check=True)
code=(R/'prepare-receipt.py').read_text().replace("D=R/'receipt'", "D=Path('/workspaces/kprog-raw/xcensus9/receipt')")
exec(compile(code,str(R/'prepare-receipt.py'),'exec'),{'__name__':'__main__'})
# Preserve the preceding independent problem receipts and retired-run record.
P=M/'kprog/results/verify-census-x86/20261203T0800Z'
for name in ('new-regressions.md','loss-register-states.txt','loss-vlog-summary.tsv','xcensus7-audit.txt','xcensus7-stop.json','xcensus7-stopped-processes.txt','generation-memory-restart.json','generation-memory-restart-processes.txt'):
 if (P/name).exists():shutil.copyfile(P/name,D/name)
if (P/'xcensus7-partial').exists():shutil.copytree(P/'xcensus7-partial',D/'xcensus7-partial',dirs_exist_ok=True)
for name in ('generation-six-workers.json','generation-six-workers-before.txt','session.md','initial-integrity-audit.json','shared-verification-audit.txt'):
 shutil.copyfile(N/name,D/name)
shutil.copyfile(N/'prepare-receipt.py',D/'prepare-session-receipt.py')
# Audit identities and summarize statuses without another load.
req={a[0]+'-'+a[2]:a for a in (l.split('\t') for l in (R/'requests.tsv').read_text().splitlines())}
dec=[json.loads(l) for l in (R/'decisions.jsonl').read_text().splitlines()]
import hashlib
loaded=0
for x in dec:
 if x['mode'] not in ('new-load','byte-identical'):continue
 a=req[x['key']];gj=Path(x.get('current_gen_json') or x['gen_json']);g=json.loads(gj.read_text());v=json.loads(Path(x['loader_json']).read_text())
 assert (g['post'],g['app'])==(a[2],a[1]),a[2]
 assert v['key']==x['key'] and v['app']==a[1],a[2]
 assert hashlib.sha256((gj.parent/'trusted_x86.bpf.o').read_bytes()).hexdigest()==x['B_sha256'],a[2]
 assert Path(x['verifier_log']).is_file(),a[2]
 loaded+=1
(D/'provenance-audit.txt').write_text(f'Checked {loaded} current B hashes, request ids, loader application identities and verifier log paths. Verification utility commit: '+(R/'verify-commit.txt').read_text().strip()+'.\n')
rows=list(csv.DictReader((D/'verdicts.tsv').open(),delimiter='\t'))
c=collections.Counter(x['status'] for x in rows)
assert sum(c.values())==391
assert c['accepted']+c['refused']==loaded
text=(D/'README.md').read_text()
text=text.replace('The generation group was stopped and resumed with two workers; all 111 completed generation records and existing loader outcomes were kept.', 'The generation group was stopped and resumed with two workers; all 111 completed generation records and existing loader outcomes were kept. At 08:17Z the session instruction raised generation to six workers. Group 1586110 was terminated, unfinished attempt logs were preserved under /workspaces/kprog-raw/xcensus9/unfinished-generation/, and generation resumed as group 1621668 with six workers. The 112 completed gen.json records and 112 unique load outcomes were retained. generation-six-workers.json records that transition.')
text+='''\n## Session continuation\n\nThe five new losses post-nviD7W, post-VDKo39, post-dvpaJS, post-xJn0TD and post-zTl1tu are assigned to the separate xregress task; its prompt names their historical isolation and fix-forward work. The source-specific census keeps their current checker decisions. The original BCC pair remains accepted in this fixed-source census.\n\nThe preceding checkpoint is 7c3c53235eb335d52455551c55e0d4e4204802c9. xcensus7-partial/ preserves its 174 completed generations and 173 loads, with the preceding stopped-run evidence. The present refresh uses its existing generation output and loader, without loading a completed B again.\n'''
(D/'README.md').write_text(text)
(N/'snapshot.json').write_text(json.dumps(dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(),counts=c,loaded=loaded,decisions=len(dec)),indent=2)+'\n')
print('provenance audit checked',loaded,'current loads; statuses',dict(c))
