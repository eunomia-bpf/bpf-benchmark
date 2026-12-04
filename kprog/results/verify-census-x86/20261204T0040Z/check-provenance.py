from pathlib import Path
import json,csv,hashlib,subprocess,datetime
R=Path('/workspaces/kprog-raw/xcensus16');M=Path('/workspaces/repository');rows=list(csv.DictReader((R/'receipt/verdicts.tsv').open(),delimiter='\t'));idx=json.loads((R/'retained-index.json').read_text());original=historical=0
for r in rows:
 if r['status']!='accepted':continue
 g=json.loads(Path(r['gen_json']).read_text());v=json.loads(Path(r['loader_json']).read_text());assert v['status']=='accepted';assert len(r['source_commit'])==len(r['verify_commit'])==40
 if g.get('source_commit'):
  assert g['source_commit']==r['source_commit'],r['post'];original+=1
 else:
  c=next(c for c in idx if c.get('loaded_gen_json',c['gen_json'])==r['gen_json'] and c['loader_json']==r['loader_json'] and c.get('loaded_source_commit',c['source_commit'])==r['source_commit'])
  evidence=M/c['source_evidence'];e=next(x for x in csv.DictReader(evidence.open(),delimiter='\t') if x['post']==r['post'])
  assert e['generator_commit']==r['source_commit'] and e['verification_tool_commit']==r['verify_commit']
  obj=Path(r['gen_json']).parent/'trusted_x86.bpf.o';data=obj.read_bytes() if obj.exists() else subprocess.check_output(['zstd','-dcq',str(obj)+'.zst'])
  assert hashlib.sha256(data).hexdigest()==e['B_sha256'],r['post']
  assert hashlib.sha256(Path(r['loader_json']).read_bytes()).hexdigest()==e['verdict_sha256'],r['post'];historical+=1
adds=[json.loads(l) for l in (R/'vindex-adds.jsonl').read_text().splitlines()];attempts=[json.loads(l) for l in (R/'load-attempts.jsonl').read_text().splitlines()]
assert len(adds)==len(attempts) and len({x['result']['key'] for x in adds})==len(adds)
out=dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(),requests=len(rows),accepted_original_generation_identity=original,accepted_historical_task_identity_and_B_verdict_hashes=historical,first_load_attempts=len(attempts),indexed_distinct_B_context_keys=len(adds))
(R/'provenance-check.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
