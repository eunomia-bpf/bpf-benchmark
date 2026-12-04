from pathlib import Path
import csv,json,gzip,re,collections,subprocess,shutil,hashlib,datetime
R=Path('/workspaces/kprog-raw/xframe28');D=R/'receipt';P=Path('/workspaces/kprog-raw/xframe27')
selected=json.loads((R/'selected.json').read_text())
summaries={x.split('\t')[0]:x.split('\t')[1:] for x in (R/'vlog-summary.tsv').read_text().splitlines()}
prior={x['post']:x for x in csv.DictReader(open(P/'inherited-receipt/programs.tsv'),delimiter='\t')}
rows=[];classes=collections.Counter();counts=collections.defaultdict(collections.Counter)
for post,x in sorted(selected.items()):
    source_patch='';source_patch_sha=''
    prov=Path(x['object']).parent/'provenance.json'
    if not x['source'] and prov.exists():
        j=json.loads(prov.read_text());x['source']=j.get('source_parent','')
        source_patch=j.get('source_patch','')
        if source_patch and Path(source_patch).exists():source_patch_sha=hashlib.sha256(Path(source_patch).read_bytes()).hexdigest()
    summary=summaries[post];message=summary[3];bi=summary[2];instruction='';excerpt=''
    if x['verdict']=='accepted':cause='retained acceptance'
    else:
        lp=Path(x['log']);opener=gzip.open if lp.suffix=='.gz' else open
        recent=collections.deque(maxlen=21)
        with opener(lp,'rt',errors='replace') as f:
            for line in f:
                line=line.rstrip();recent.append(line)
                if re.match(r'^\d+: \(',line):instruction=line
                if line.startswith('verification time'):
                    excerpt='\n'.join(recent);break
        cause=('stack frame > 512 B' if 'invalid write to stack' in message and (m:=re.search(r'off=(-?\d+)',message)) and int(m[1]) < -512 else
               'scalar address type' if 'invalid mem access' in message and 'scalar' in message else
               'helper/program type' if 'non-sleepable' in message else
               'processed instruction limit' if 'too large' in message else 'checker condition')
        (D/'excerpts').mkdir(exist_ok=True);(D/'excerpts'/(post+'.txt')).write_text(excerpt+'\n')
    classes[cause]+=1;counts[x['app']]['total']+=1;counts[x['app']][x['verdict']]+=1
    old=prior.get(post,{});before=old.get('before','refused')
    rows.append(dict(post=post,app=x['app'],before=before,retained_verdict=x['verdict'],source_commit=x['source'],source_patch=source_patch,source_patch_sha256=source_patch_sha,object=x['object'],log=x['log'],B_index=bi,first_error=message,instruction=instruction,cause=cause,basis=x['basis']))
assert len(rows)==69 and classes['retained acceptance']==14
assert all(x['source_commit'] for x in rows)
assert all(Path(x['log']).exists() for x in rows)
assert len({x['post'] for x in rows})==69
with (D/'frame-causes.tsv').open('w') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t');w.writeheader();w.writerows(rows)
for name in ['all-requests.tsv','verify-source.json','candidate.patch','finish.log','vlog-summary.tsv']:
    shutil.copy2(P/('receipt/'+name if name=='candidate.patch' else name),D/name)
shutil.copy2(R/'vlog-summary.tsv',D/'cohort-vlog-summary.tsv')
shutil.copy2(P/'receipt/programs.tsv',D/'candidate-programs.tsv')
shutil.copy2(P/'receipt/counts.json',D/'candidate-counts.json')
shutil.copy2('/workspaces/kprog-raw/xframe19/frame-objects.tsv',D/'historical-frame-objects.tsv')
shutil.copy2('/workspaces/kprog-raw/xframe19/source-check.json',D/'historical-frame-source.json')
for p in (P/'decisions').glob('*.json'):shutil.copy2(p,D/p.name)
for root in ['gen','gen-memory','gen-added']:
    for p in (P/root).glob('*/gen.json'):shutil.copy2(p,D/(root+'-'+p.parent.name+'-gen.json'))
for post in ['post-6yvtCV','post-MtIuQx']:
    j=json.loads((P/'decisions'/(post+'.json')).read_text());shutil.copy2(j['log'],D/(post+'.log.gz'))
metadata=dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(),candidate='27e287835af67af3e970b8bf74b44745728928df',verify_commit='508fd438b146880fc4b7de0b44b8087745cb7257',counts=counts,causes=classes,actual_new_loads=2,reused_equal_B=1,active_processes=0)
(D/'counts.json').write_text(json.dumps(metadata,indent=2))
idx_records={p:{k:v for k,v in x.items() if k!='index'} | ({'index_key':x['index']['key'],'B_digest':x['index']['B_digest'],'context_digest':x['index']['context_digest']} if 'index' in x else {}) for p,x in selected.items()}
(D/'retained-records.json').write_text(json.dumps(idx_records,indent=2))
print(json.dumps(dict(rows=len(rows),counts=counts,causes=classes),sort_keys=True))
