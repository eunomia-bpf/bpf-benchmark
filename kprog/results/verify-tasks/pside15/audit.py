import gzip,hashlib,json,subprocess,datetime
from pathlib import Path
root=Path('/workspaces/repository')
raw=Path('/workspaces/kprog-raw/pside15')
old=root/'kprog/results/verify-tasks/pside'
def run(*args):
 return subprocess.check_output(args,cwd=root,text=True,stdin=subprocess.DEVNULL)
def sha(path):
 return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def excerpt(path,start,end):
 lines=(root/path).read_text().splitlines()
 return {'path':path,'sha256':sha(root/path),'first_line':start,'last_line':end,'text':'\n'.join(f'{i+1}: {lines[i]}' for i in range(start-1,end))}
prior=json.loads((old/'pside11-candidate-validation.json').read_text())
e={'task':'pside15','time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'worktree_base':run('git','-C','/var/tmp/kprog-worktrees/kprog-pside15','rev-parse','HEAD').strip(),
 'shared_head_at_audit':run('git','rev-parse','HEAD').strip(),
 'kernel_commit':run('git','-C','vendor/linux-framework','rev-parse','HEAD').strip(),
 'generation_source':prior['base'],'verify_source_commit':prior['verify_source_commit'],
 'layout_evidence':json.loads((old/'pside8-layouts.json').read_text()),
 'records':[], 'generations':0,'loads':0,'kernel_executions':0,
 'guard_fact':'(read_u32(entry+88) | 8) == 10 iff read_u32(entry+88) in {2,10}; read_u64(entry+168) != 0',
 'provenance_conclusion':'These instruction-local facts establish no pointer provenance for entry+168. A whole-entry-domain invariant would be needed to refine them; none was established in this audit.',
 'semantic_verdict':'No new whole-P semantic classification. Retained B refusals remain tied to their original objects and contexts.'}
assert [v for v in range(65536) if (v|8)==10]==[2,10]
e['guard_reason']='OR8 preserves every bit except bit3; equality to10 forces every bit above bit3 to zero. This argument covers the full 32-bit load.'
for r in prior['records']:
 p=Path(r['object']).with_name('trusted_'+r['arch']+'.proof.o')
 dis=run('/usr/bin/llvm-objdump-18','-dr',str(p)).splitlines()
 start=next(i for i,line in enumerate(dis) if '<cgroup_skb_' in line)
 end=next(i for i in range(start,len(dis)) if 'bpf_sk_fullsock' in dis[i])
 text='\n'.join(dis[start:end+1]); (raw/(r['request']+'-P-entry.txt')).write_text(text+'\n')
 log=gzip.open(r['log'],'rt').read().splitlines()
 fail=next(i for i,line in enumerate(log) if 'type=scalar expected=sock' in line)
 x=json.loads(run('python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py','lookup',r['object'],r['context']))
 assert x['match'] and x['verdict']=='refused' and x['matching_loads']==1
 rec={k:r[k] for k in ['request','arch','object','context','log','B_digest','P_same']}
 rec.update({'P_object':str(p),'P_sha256':sha(p),'B_sha256':sha(r['object']),
  'context_sha256':sha(r['context']),'log_sha256':sha(r['log']),
  'P_entry_disassembly':text,'B_refusal_excerpt':'\n'.join(log[max(0,fail-10):fail+2]),
  'index_lookup':{k:v for k,v in x.items() if k!='context'}})
 e['records'].append(rec)
for r in e['records']:
 assert ('0x58' in r['P_entry_disassembly'] and '0xa8' in r['P_entry_disassembly'])
e['source_excerpts']=[excerpt(*x) for x in [
 ('kprog/x86/README.md',81,95),
 ('vendor/linux-framework/net/core/filter.c',1889,1899),
 ('vendor/linux-framework/net/core/filter.c',9957,9978),
 ('vendor/linux-framework/net/core/filter.c',10098,10102),
 ('vendor/linux-framework/kernel/bpf/cgroup.c',1561,1623),
 ('vendor/linux-framework/net/core/skbuff.c',308,335),
 ('vendor/linux-framework/net/core/skbuff.c',388,413),
 ('vendor/linux-framework/net/bpf/test_run.c',985,1076),
 ('vendor/linux-framework/net/bpf/test_run.c',1118,1196),
 ('vendor/linux-framework/include/linux/skbuff.h',1057,1080)]]
e['counts']=[{'application':'Tracee','arch':a,'scope':'four named requests','before_accepted':0,'after_accepted':0,'total':2} for a in ['x86','arm64']]
(raw/'evidence.json').write_text(json.dumps(e,indent=2)+'\n')
(raw/'vlog.tsv').write_text(run('python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',*[r['log'] for r in e['records']]))
print('Audited four retained P/B pairs; index matches=4; historical loads per pair=1; new generations=0; new loads=0.')
print('Evidence:',raw/'evidence.json')
