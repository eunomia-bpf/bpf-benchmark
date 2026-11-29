from pathlib import Path
import gzip,hashlib,json,re,subprocess,sys
r=Path(__file__).parent;root=Path('/workspaces/repository');f=root/'kprog/formal';label='cilium-caller-config-byte-data-route';phase=label+'-accepted';d=f/('results/m5-'+label)
plan=json.loads((r/(label+'-plan.json')).read_text());seals=plan['sources'];labels=plan['checks'];parent=json.loads((r/'formal-caller-config-byte-copy-path-accepted-20261129.json').read_text())
assert parent['peer_staging_equal'] and parent['validation']['full_jobs']==1842
cleanup=json.loads((r/'cleanup-config-byte-copy-path-index-20261129.json').read_text());assert cleanup['status']=='removed-finished-unused-index' and cleanup['shared_index_before']==cleanup['shared_index_after'] and not Path(cleanup['index']).exists()
subprocess.run(['git','merge-base','--is-ancestor',parent['commit'],'origin/master'],cwd=root,check=True)
for ns,item in seals.items():assert hashlib.sha256((f/item['path']).read_bytes()).hexdigest()==item['sha256']
for lab in labels.values():assert json.loads((r/(lab+'.json')).read_text())['exit']==0
ns='Arm64CiliumCallerConfigByteDataRoute';canonical=f/('KProgFormal/ClightRefinement/'+ns+'.lean');assert not canonical.exists();(f/seals[ns]['path']).rename(canonical);seals[ns]['path']='KProgFormal/ClightRefinement/'+ns+'.lean'
def run(short,*cmd):subprocess.run([sys.executable,str(r/'run-cpus20-23-no-timing.py'),label+'-'+short,*cmd],check=True,stdin=subprocess.DEVNULL)
run('focus1','lake','build','+KProgFormal.ClightRefinement.'+ns);labels['focused']=label+'-focus1'
p=f/'KProgFormal.lean';text=p.read_text();imp='import KProgFormal.ClightRefinement.'+ns+'\n';assert imp not in text;p.write_text(text+imp)
run('root1','flock','-n','-x','/workspaces/.agent-state/kprog-lanes/locks/formal-full-check','lake','build');labels['root']=label+'-root1'
names={ns:['source','execute']};q='import KProgFormal\n'
for ns,items in names.items():
 for n in items:
  symbol='KProgFormal.ClightRefinement.'+ns+'.'+n;q+='#check '+symbol+'\n#print axioms '+symbol+'\n'
(d/'Query.lean').write_text(q);run('public1','lake','env','lean','-j4','results/m5-'+label+'/Query.lean');labels['public']=label+'-public1'
receipts={}
for key,lab in labels.items():
 v=json.loads((r/(lab+'.json')).read_text());assert v['exit']==0;log=(r/(lab+'.log')).read_bytes();assert b'error:' not in log and b'sorryAx' not in log;receipts[key]=v;(d/(key+'.log.gz')).write_bytes(gzip.compress(log,mtime=0))
pub=(r/(label+'-public1.log')).read_text();assert pub.count('depends on axioms:')+pub.count('does not depend on any axioms')==2
for a in re.findall(r'depends on axioms:\s*\[([^]]*)\]',pub):assert set(x.strip() for x in a.split(',')) <= {'propext','Classical.choice','Quot.sound','CC.externalFunctionsSem','CC.inlineAssemblySem'},a
for ns,item in seals.items():assert hashlib.sha256((f/item['path']).read_bytes()).hexdigest()==item['sha256']
negative=json.loads((d/'diagnostics.json').read_text()) if (d/'diagnostics.json').exists() else []
for item in negative:
 lab=label+'-stage'+str(item['stage']);assert json.loads((r/(lab+'.json')).read_text())['exit']!=0
 assert gzip.decompress((d/('stage'+str(item['stage'])+'.log.gz')).read_bytes())==(r/(lab+'.log')).read_bytes()
 assert (d/('stage'+str(item['stage'])+'-failure.json')).read_bytes()==(r/(lab+'.json')).read_bytes()
 assert hashlib.sha256((d/('stage'+str(item['stage'])+'-source.lean')).read_bytes()).hexdigest()==item['source_sha256']
jcomponents=[int(x) for x in re.findall(r'original constant data component: (\d+) internal source steps',(r/(labels['direct']+'.log')).read_text())];assert len(components)==3;count=sum(components)+12
obs=f'Actual original post-kind6 data prefix executes {count} internal transitions on arbitrary e/le/post-provider heap and derives memory_off2=0 before the original tag-table loop633/634. Original unsupported-form/preupdate/address-offset gates are interpreted, with every real source transition kernel-checked. SAME reached heap is proved by these internal steps; no provider purity/faultfree/access-map identity, completed reader Run or native agreement is assumed. Actual tag-table reads/data source routing/memcpy setup/W9writer/native event/world/CBZ/wholeP remain M5.'

v={'scope':'actual original constant post-provider data address setup before tag read','parent_commit':parent['commit'],'sources':seals,'receipts':receipts,'full_jobs':jobs,'root_queries':names,'diagnostics':negative,'observations':obs,'axiom_scope':'2 public queries checked against existing base/imported CompCert whitelist; no new/native-evaluation axioms','boundary':'Actual postFFI invocation-world/table loads, data source routing and byte-copy setup, W9/native event/CBZ/wholeP/recount remain beforeM6.','resource_assignment':'CPUs20-23/4workers/nice0/48GiB/default200kheartbeat512recursion/Elab.asyncfalse/no timinglock/fullrootEX-NB','raw':str(r)}
(d/'validation.json').write_text(json.dumps(v,indent=2)+'\n');(d/'previous-index-cleanup.json').write_bytes((r/'cleanup-config-byte-copy-path-index-20261129.json').read_bytes());(d/'README.md').write_text(obs+' See validation.json.\n')
todo=root/'kprog/docs/todo.md';text=todo.read_text();rows=[x for x in text.splitlines(True) if 'formal：证明迁移 M5–M6。' in x];assert len(rows)==1;row=rows[0];at=row.rfind('下一步');assert at>=0
note=f'CURRENT原kind6后data常量地址/unsupported-preupdate/offset setup实际{count}步到原tagloop633/634，原执行导memory_off2=0/保任意postFFIheap；无providerpurity-faultfree-Run-nativeagreementoracle；fullLake{jobs}/2根查询（formal/results/m5-cilium-caller-config-byte-data-route）；真实currenttable/world/data-route/W9/nativeevent/wholeP-recount继续。';todo.write_text(text.replace(row,row[:at]+note+row[at:]))
paths=['kprog/formal/KProgFormal.lean','kprog/docs/todo.md']+['kprog/formal/'+x['path'] for x in seals.values()]+[str(p.relative_to(root)) for p in sorted(d.iterdir())]
(r/(phase+'-paths.json')).write_text(json.dumps(paths,indent=2)+'\n')
subprocess.run([sys.executable,str(r/'publish-cilium-caller-config-byte-data-route-local.py'),phase,'Execute the original post-provider data address setup'],check=True,stdin=subprocess.DEVNULL)
subprocess.run([sys.executable,str(r/'audit-cilium-caller-config-byte-data-route-local.py')],check=True,stdin=subprocess.DEVNULL)
subprocess.run([sys.executable,str(r/'cleanup-config-byte-data-route-index.py')],check=True,stdin=subprocess.DEVNULL)
