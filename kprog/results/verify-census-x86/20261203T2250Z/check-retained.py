from pathlib import Path
import json,csv,sys,shutil
sys.path.insert(0,'/workspaces/kprog-raw/xcensus14')
import vindex_gate as v
R=Path('/workspaces/kprog-raw/xcensus14');O=Path('/workspaces/kprog-raw/xcensus15/retained-check');O.mkdir(exist_ok=True)
idx=json.loads((R/'retained-index.json').read_text());bylog={x['verifier_log']:x for x in idx if x['source_commit'] and x['verify_commit']}
actual=list(csv.DictReader(Path('/workspaces/kprog-raw/coordinator/vindex.tsv').open(),delimiter='\t'))
binary=v.hashlib.sha256(v.BINARY.read_bytes()).hexdigest()
hit=next(x for x in actual if x['task']=='xhelparg15')
obj=Path(hit['object']);gp=obj.parent/'gen.json';raw=obj.parent.parent.parent
g=json.loads(gp.read_text())
origin=dict(post=g['post'],key=g['run']+'-'+g['post'],object=str(obj),gen_json=str(gp),loader_json=str(Path(hit['log']).with_suffix('').with_suffix('.json')),verifier_log=hit['log'],status=hit['verdict'],source_commit=g['source_commit'],verify_commit=(raw/'verify-commit.txt').read_text().strip(),receipt=str(raw))
bylog[hit['log']]=origin
origin=bylog[hit['log']];g=json.loads(Path(origin['gen_json']).read_text())
d=dict(post=origin['post'],key=origin['key'],current_gen_json=origin['gen_json'],source_commit=g['source_commit'])
(O/'retained-index.json').write_text(json.dumps(idx));(O/'load-attempts.jsonl').touch();v.R=O
v.retained(d,dict(hit,match=True))
saved=json.loads((O/'vindex-retained.jsonl').read_text().splitlines()[-1])
assert saved['loaded_source_commit']==origin.get('loaded_source_commit',origin['source_commit'])
assert saved['loaded_gen_json']==origin.get('loaded_gen_json',origin['gen_json'])
assert saved['loader_json']==origin['loader_json']
assert saved['verifier_log']==origin['verifier_log']
assert saved['status']==origin['status']
assert origin['receipt'] in saved['receipt'] or all(x in saved['receipt'].split(';') for x in origin['receipt'].split(';'))
c=json.loads(hit['context'])
ctx=O/'actual-context.json';ctx.write_text(json.dumps(c))
p=v.subprocess.run(['python3',v.TOOL,'lookup',origin['object'],str(ctx)],stdin=v.subprocess.DEVNULL,capture_output=True,text=True,check=True)
match=json.loads(p.stdout);assert match['match'] and match['verdict']==origin['status']
print(json.dumps(dict(post=origin['post'],verdict=origin['status'],origin_log=origin['verifier_log'],loaded_source=saved['loaded_source_commit'],verify_commit=saved['verify_commit'],lookup=match,actual_loads=0),indent=2))
