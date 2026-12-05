from pathlib import Path
import sys,csv,json,re,collections,datetime,subprocess,fcntl,hashlib,shutil
R=Path('/workspaces/kprog-raw/census25');ROOT=Path('/workspaces/repository');D=ROOT/'kprog/results/verify-tasks/census25';D.mkdir(exist_ok=True)
T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools');sys.path.insert(0,str(T));import vindex
now=datetime.datetime.now(datetime.timezone.utc).isoformat();head=subprocess.check_output(['git','rev-parse','master'],text=True).strip()
with Path(vindex.INDEX).open() as f:
 fcntl.flock(f,fcntl.LOCK_SH);ix=vindex.read_rows(f)
(R/'index-snapshot.tsv').write_text('')
def table(path,rows,fields=None):
 fields=fields or list(rows[0]);f=path.open('w');w=csv.DictWriter(f,fields,delimiter='\t',lineterminator='\n',extrasaction='ignore');w.writeheader();w.writerows(rows);f.close()
table(R/'index-snapshot.tsv',ix)
byrequest=collections.defaultdict(list)
for x in ix:byrequest[x['request']].append(x)
# Preserve request reuse explicitly published by the landed copy/fill receipt.
aliases={}
for r in csv.DictReader(open(ROOT/'kprog/results/verify-tasks/copyhelper/round43/verdicts.tsv'),delimiter='\t'):
 if r['mode']=='indexed-equivalent-within-batch':
  c=json.loads(Path(r['context']).read_text());res=vindex.lookup(r['B'],c,index=R/'index-snapshot.tsv');assert res['match'] and res['verdict']==r['status'];aliases[(r['arch'],r['post'])]=(res,r)
(R/'alias-lookups.json').write_text(json.dumps({a+':'+p:dict(index=x,receipt=r) for (a,p),(x,r) in aliases.items()},indent=2)+'\n')
# Current continuation names come from today's prompt files; previous names establish cohort membership.
P=Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx');prompts={};families=collections.defaultdict(list)
for p in P.glob('*/prompt.md'):
 if datetime.datetime.fromtimestamp(p.stat().st_mtime,datetime.timezone.utc).date().isoformat()!='2026-12-05':continue
 s=p.read_text();n=p.parent.name;prompts[n]=dict(path=str(p),mtime=p.stat().st_mtime,text=s);families[re.sub(r'\d+$','',n)].append(n)
latest={k:max(v,key=lambda n:prompts[n]['mtime']) for k,v in families.items()}
active=['xframe','xlimit','xlsframe','arange','atetframe','aframe','agenerr','copyhelper']
owners={};ownerbasis={}
def own(arch,posts,task,basis,kind):
 for post in posts:owners[arch,post]=(task,kind);ownerbasis[arch,post]=basis
def posts_file(rel):return set(re.findall(r'post-[A-Za-z0-9]{6}',(ROOT/rel).read_text()))
for fam in active:
 ns=families.get(fam,[]);posts=set()
 for n in ns:posts.update(re.findall(r'post-[A-Za-z0-9]{6}',prompts[n]['text']))
 arch='x86' if fam in ['xframe','xlimit','xlsframe'] else 'arm64'
 own(arch,posts,latest[fam],prompts[latest[fam]]['path']+'; explicit requests in today continuation prompts','running')
for arch,fam,rel in [('arm64','arange','kprog/results/verify-tasks/arange35/retained-verdicts.tsv'),('arm64','atetframe','kprog/results/verify-tasks/atetframe15/programs.tsv')]:own(arch,posts_file(rel),latest[fam],rel+'; '+prompts[latest[fam]]['path'],'running')
# The continuation retains responsibility for the original pending copy/fill cohort.
for r in csv.DictReader(open(ROOT/'kprog/results/verify-tasks/copyhelper/round43/verdicts.tsv'),delimiter='\t'):
 if (r['arch'],r['post']) not in owners:own(r['arch'],[r['post']],latest['copyhelper'],'kprog/results/verify-tasks/copyhelper/round43/verdicts.tsv; '+prompts[latest['copyhelper']]['path'],'running')
for r in csv.DictReader(open(ROOT/'kprog/results/verify-tasks/xframe/xframe28/frame-causes.tsv'),delimiter='\t'):
 if '512' in r['cause'] and ('x86',r['post']) not in owners:own('x86',[r['post']],latest['xframe'],'kprog/results/verify-tasks/xframe/xframe28/frame-causes.tsv; '+prompts[latest['xframe']]['path'],'running')
# Closing inquiries own their exact named cohorts; these do not assert a runtime failure.
for arch,task,rel in [('arm64','amapmath3','programs.tsv'),('x86','xtetfilter22','summary.json'),('arm64','asubptr12','evidence.json'),('x86','xrange14','programs.tsv')]:
 p=ROOT/'kprog/results/verify-tasks'/task/rel
 if task=='xtetfilter22':ps={r['request'] for r in json.loads(p.read_text())['requests']}
 else:ps=set(re.findall(r'post-[A-Za-z0-9]{6}',p.read_text()))
 own(arch,ps,task,str(p.relative_to(ROOT)),'closed-inquiry')
for arch in ['x86','arm64']:
 ps=posts_file('kprog/results/verify-tasks/pside36/evidence.json');own(arch,ps,'pside36','kprog/results/verify-tasks/pside36/evidence.json','closed-inquiry')
# Record all ownership evidence snapshots, including prompts that establish scope.
(R/'prompts.json').write_text(json.dumps(prompts,indent=2)+'\n')
inputs={'x86':'kprog/results/verify-census-x86/20261204T173059Z-refresh3/verdicts.tsv','arm64':'kprog/results/verify-census-arm64/20261204T091305Z-refresh/verdicts.tsv'}
rows=[];lookups=[]
for arch,rel in inputs.items():
 for b in csv.DictReader(open(ROOT/rel),delimiter='\t'):
  post=b['post'];candidates=[x for req,xs in byrequest.items() if req.startswith(arch+'_') and req.endswith('-'+post) for x in xs];assert candidates,(arch,post)
  accepted=[x for x in candidates if x['verdict']=='accepted'];selected=max(accepted or candidates,key=lambda x:(x['time'],x['log']));alias=None
  if b['status']=='accepted' and not accepted:
   bs=[x for x in ix if x['log']==b.get('verifier_log',b.get('log',''))]
   selected=bs[0] if bs else dict(object=b.get('retained_B') or (b.get('B','') if b.get('B','').endswith('.o') else ''),context='{}',request=candidates[0]['request'],task='retained-census',verdict='accepted',log=b.get('verifier_log',b.get('log','')),key='',B_digest='')
  if (arch,post) in aliases:
   a,alias=aliases[arch,post]
   if a['verdict']=='accepted' or not accepted:selected=a
  # Read-only retained lookup by its indexed identity. Validate context normalization and B digest identity.
  if selected['key']:
   identity=vindex.identity(selected['object'],json.loads(selected['context']),b_digest=selected['B_digest']);assert identity[0]==selected['key']
   found=vindex.retained(ix,selected['key']);assert found['match'] and found['verdict']==selected['verdict'];lookups.append(dict(arch=arch,post=post,**found))
  else:found=selected
  status='accepted' if b['status']=='accepted' or found['verdict']=='accepted' else 'refused'
  assert status==found['verdict'],(arch,post,b['status'],found['verdict'])
  kind='retained-acceptance' if status=='accepted' else owners.get((arch,post),('','uncovered'))[1]
  owner=(alias and 'copyhelper/round43') or (selected['task'] if status=='accepted' else owners.get((arch,post),('',''))[0])
  receipt='kprog/results/verify-tasks/'+owner
  if not (ROOT/receipt).exists() and owner.startswith('copyhelper'):receipt='kprog/results/verify-tasks/copyhelper/round'+re.sub(r'\D','',owner)
  source=b.get('source_commit','');gp=Path(selected['object']).parent/'gen.json'
  if gp.exists():source=json.loads(gp.read_text()).get('source_commit',source)
  rows.append(dict(arch=arch,request=post,request_context=(alias and json.loads(Path(alias['context']).read_text())['request']) or selected['request'],application=b['app'],entry=b['entry'],status=status,first_refusal_class='',B_index='',first_refusal='',processed='',owner=owner,ownership=kind,ownership_evidence=ownerbasis.get((arch,post),rel if b['status']=='accepted' else receipt),receipt=receipt if (ROOT/receipt).exists() else '',index_key=found['key'],indexed_request=found['request'],indexed_task=found['task'],B_object=selected['object'],verifier_log=found['log'],source_commit=source,baseline_status=b['status'],baseline_receipt=rel))
# Summarize only refusing logs, once each. No checker load is performed.
logs=list(dict.fromkeys(r['verifier_log'] for r in rows if r['status']=='refused'))
with (R/'vlog-summary.tsv').open('w') as f:subprocess.run([sys.executable,str(T/'vlog.py'),*logs],stdin=subprocess.DEVNULL,stdout=f,check=True)
summaries={l.split('\t')[0]:l.split('\t')[1:] for l in (R/'vlog-summary.tsv').read_text().splitlines()}
def klass(msg,processed):
 s=msg.lower()
 if '16777217' in processed or 'too many' in s and ('insn' in s or 'instruction' in s):return 'processed instruction limit'
 if 'stack' in s and any(x in s for x in ['512','off=-','combined','depth','size']):return 'stack frame or call-chain bound'
 if 'max value' in s or 'min value' in s or 'unbounded' in s or 'outside of' in s or 'negative' in s or 'math between' in s:return 'value interval bound'
 if 'scalar' in s and ('invalid mem' in s or 'invalid access' in s):return 'scalar memory access'
 if 'expected=' in s or 'type=' in s or 'arg' in s:return 'helper argument type'
 if 'invalid access' in s or 'out of bounds' in s:return 'memory access bound'
 if 'func' in s or 'btf' in s:return 'function metadata or type'
 return 'other static refusal'
for r in rows:
 if r['status']=='accepted':r.update(first_refusal_class='accepted',B_index='-',processed='');continue
 s=summaries[r['verifier_log']];assert len(s)==5,(r['request'],s)
 r.update(B_index=s[1],first_refusal=s[2],processed=s[3].removeprefix('processed='),first_refusal_class=klass(s[2],s[3]))
 if r['arch']=='x86' and r['application'] in ['tetragon','tracee'] and r['first_refusal_class']=='stack frame or call-chain bound' and r['ownership']=='uncovered':
  r.update(owner=latest['xframe'],ownership='running',ownership_evidence=prompts[latest['xframe']]['path']+'; full Tetragon/Tracee frame cohort',receipt='')
for arch in inputs:table(D/(arch+'.tsv'),[r for r in rows if r['arch']==arch])
counts=[];groups=[];uncovered=[]
for arch in inputs:
 for app in sorted({r['application'] for r in rows if r['arch']==arch}):
  rs=[r for r in rows if r['arch']==arch and r['application']==app];counts.append(dict(arch=arch,application=app,total=len(rs),before_accepted=sum(r['baseline_status']=='accepted' for r in rs),accepted=sum(r['status']=='accepted' for r in rs),refused=sum(r['status']=='refused' for r in rs),running=sum(r['status']=='refused' and r['ownership']=='running' for r in rs),closed_inquiry=sum(r['status']=='refused' and r['ownership']=='closed-inquiry' for r in rs),uncovered=sum(r['ownership']=='uncovered' for r in rs)))
 for cl in sorted({r['first_refusal_class'] for r in rows if r['arch']==arch and r['status']=='refused'}):
  rs=[r for r in rows if r['arch']==arch and r['first_refusal_class']==cl];u=[r for r in rs if r['ownership']=='uncovered'];groups.append(dict(arch=arch,first_refusal_class=cl,count=len(rs),running=sum(r['ownership']=='running' for r in rs),closed_inquiry=sum(r['ownership']=='closed-inquiry' for r in rs),uncovered=len(u),requests=','.join(r['request'] for r in rs)))
  if u:uncovered.append(dict(arch=arch,first_refusal_class=cl,count=len(u),representative=u[0]['request'],B_index=u[0]['B_index'],first_refusal=u[0]['first_refusal'],B_object=u[0]['B_object'],verifier_log=u[0]['verifier_log'],requests=','.join(r['request'] for r in u)))
table(D/'application-counts.tsv',counts);table(D/'refusal-groups.tsv',groups);table(D/'uncovered.tsv',uncovered,['arch','first_refusal_class','count','representative','B_index','first_refusal','B_object','verifier_log','requests'])
(R/'lookups.json').write_text(json.dumps(lookups,indent=2)+'\n');(D/'snapshot.json').write_text(json.dumps(dict(snapshot=now,master=head,inputs=inputs,index_rows=len(ix),index_sha256=hashlib.sha256((R/'index-snapshot.tsv').read_bytes()).hexdigest(),lookups=len(lookups),alias_lookups=len(aliases),generations=0,loads=0,counts=counts,active_tasks={f:latest[f] for f in active}),indent=2)+'\n')
print(json.dumps(dict(counts=counts,uncovered=uncovered),indent=None))
