from pathlib import Path
import json,csv,gzip,hashlib,subprocess,collections,shutil
R=Path('/workspaces/kprog-raw/vfhist3');DEST=R/'receipt';DEST.mkdir(exist_ok=True)
a=json.loads((R/'final-inventory.json').read_text());ev=json.loads((R/'instruction-evidence.json').read_text());checks=json.loads((R/'current-checks.json').read_text());source=subprocess.check_output(['git','-C','/var/tmp/kprog-worktrees/kprog-vfhist3','rev-parse','HEAD'],stdin=subprocess.DEVNULL,text=True).strip()
fields=['request','app','entry','groups','status','owner','retained_verdict','retained_B','retained_log','source_commit','comparison','claim','first_instruction','processed','P_mapping','evidence']
rows=[]
for x in sorted(a,key=lambda q:(q['app'],q['post'])):
 c=checks.get(x['key'],{});o=x['latest_indexed'] or {};v=ev.get(x['key'],{});s=v.get('vlog','').split('\t');acc=x['indexed_acceptances'];ret=max(acc,key=lambda q:q['time']) if acc else o
 if x['status']=='retained-acceptance' and not c:ret=x['census'] if x['census'].get('status')=='accepted' and not acc else ret
 status=x['status'];mapping=v.get('P_mapping',{});first=next((q for q in s if q.startswith('B') and q[1:].isdigit()),'');processed=next((q for q in s if q.startswith('processed=')),'')
 row=dict(request=x['key'],app=x['app'],entry=x['entry'],groups=';'.join(x['groups']),status=status,owner=';'.join(y['line'] for y in x['owners']) if status=='owned' else '',retained_verdict=c.get('retained_verdict',c.get('status') if c.get('status') in ['accepted','refused'] else ret.get('verdict',ret.get('status',''))),retained_B=c.get('B') or ret.get('object',ret.get('B','')),retained_log=c.get('log') or ret.get('log',ret.get('verifier_log','')),source_commit=c.get('generation',{}).get('source_commit',ret.get('source_commit','')),comparison=c.get('comparison',{}).get('stdout','').strip(),claim=c.get('claim',{}).get('exit',''),first_instruction=first,processed=processed,P_mapping=json.dumps(mapping,sort_keys=True) if mapping else '',evidence=';'.join(y['evidence'] for y in x['owners']) if status=='owned' else mapping.get('evidence',''))
 rows.append(row)
with (DEST/'programs.tsv').open('w') as f:
 w=csv.DictWriter(f,fields,delimiter='\t');w.writeheader();w.writerows(rows)
counts=[]
for app in sorted({x['app'] for x in a}):
 aa=[x for x in a if x['app']==app];new=sum(c.get('status')=='accepted' for k,c in checks.items() if any(x['key']==k for x in aa));before=sum(x['status']=='retained-acceptance' and x['key'] not in checks for x in aa);counts.append(dict(app=app,named=len(aa),before_accepted=before,after_accepted=before+new,owned=sum(x['status']=='owned' for x in aa),current_refusal=sum(x['status']=='current-refusal' for x in aa),pending=sum(x['status']=='needs-refresh' for x in aa)))
with (DEST/'counts.tsv').open('w') as f:
 w=csv.DictWriter(f,list(counts[0]),delimiter='\t');w.writeheader();w.writerows(counts)
for n in ['inventory.json','final-inventory.json','retained-lookups.json','instruction-evidence.json','current-checks.json','inner-shape-evidence.json']:
 (DEST/(n+'.gz')).write_bytes(gzip.compress((R/n).read_bytes(),mtime=0))
for n in ['inventory.py','lookup.py','check_ready.py','btf_mapping.py','evidence.py','receipt.py','requests.tsv','jobs.json']:
 shutil.copy2(R/n,DEST/n)
for p in (R/'gen').glob('*/gen.json'):
 name=p.parent.name;shutil.copy2(p,DEST/(name+'-generation.json'))
manifest={str(p.relative_to(DEST)):hashlib.sha256(p.read_bytes()).hexdigest() for p in DEST.iterdir() if p.is_file()};(DEST/'sha256.json').write_text(json.dumps(manifest,indent=2));print('source',source,'counts',counts,'receipt bytes',sum(p.stat().st_size for p in DEST.iterdir()))
