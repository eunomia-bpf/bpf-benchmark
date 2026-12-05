from pathlib import Path
import json,hashlib,subprocess,datetime,collections
S=Path('/workspaces/repository');K=S/'vendor/linux-framework';R=Path('/workspaces/kprog-raw/pside30');W=Path('/var/tmp/kprog-worktrees/kprog-pside30')
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def run(args,cwd=S):
 p=subprocess.run(args,cwd=cwd,stdin=subprocess.DEVNULL,capture_output=True,text=True);assert p.returncode==0,(args,p.stderr[:400]);return p.stdout
prev=json.load(open(S/'kprog/results/verify-tasks/pside29/evidence.json'))
ranges=[('include/linux/indirect_call_wrapper.h',5,49),('net/ipv4/tcp_bpf.c',15,31),('net/core/skmsg.c',544,584),('net/core/skmsg.c',695,727),('net/core/skmsg.c',832,840),('net/core/skmsg.c',906,917),('net/core/skmsg.c',957,993),('net/core/skmsg.c',1030,1089),('net/core/skmsg.c',1109,1136),('net/strparser/strparser.c',88,125),('net/strparser/strparser.c',129,208),('net/strparser/strparser.c',294,305),('net/core/skbuff.c',1105,1129),('net/core/skbuff.c',1175,1204),('net/core/skbuff.c',1223,1238),('net/core/skbuff.c',1287,1306),('net/core/skbuff.c',1611,1642),('net/core/skbuff.c',1648,1667),('net/core/skbuff.c',2869,2887),('net/core/skbuff.c',2912,2959),('net/core/skbuff.c',2987,2994),('kernel/bpf/btf.c',8764,8805),('kernel/bpf/btf.c',8807,8872),('kernel/bpf/helpers.c',4690,4722),('net/core/filter.c',12443,12521),('net/core/filter.c',12135,12149),('kernel/bpf/verifier.c',13729,13739),('kernel/bpf/verifier.c',14018,14041)]
ranges += [('kernel/bpf/verifier.c',8477,8503),('net/core/filter.c',11319,11324),('kernel/trace/bpf_trace.c',1470,1473),('kernel/trace/bpf_trace.c',1792,1806),('net/strparser/strparser.c',95,129),('net/strparser/strparser.c',500,514)]
ranges += [('fs/bpf_fs_kfuncs.c',368,374),('kernel/trace/bpf_trace.c',3358,3367),('net/core/filter.c',12563,12569)]
windows=[];matches={}
for f,a,b in ranges:
 p=K/f;ls=p.read_text().splitlines();assert b<=len(ls),(f,b,len(ls));windows.append({'path':f,'first':a,'last':b,'source_sha256':sha(p),'excerpt':'\n'.join(f'{i+1}: {ls[i]}' for i in range(a-1,b))})
 if f not in matches:matches[f]=hashlib.sha256(run(['git','show','HEAD:'+f],K).encode()).hexdigest()==sha(p)
assert all(matches.values())
records=[]
for old in prev['records']:
 d={k:old[k] for k in ['request','arch','object','context','log','P_object','P_entry_disassembly','B_refusal_excerpt','generation_source','verify_source_commit']}
 d['hashes']={k:sha(d[v]) for k,v in [('P_sha256','P_object'),('B_sha256','object'),('context_sha256','context'),('log_sha256','log')]};assert d['hashes']==old['hashes'];d['hashes_match_pside29']=True;records.append(d)
sets=[json.load(open(R/(a+'-target-sets.json'))) for a in ['x86','arm64']]
for d in sets:
 inherited=next(x for x in prev['executable_poison_evidence'] if x['arch']==d['arch']);assert d['sha256']==inherited['sha256']
assert sets[1]['btf_sha256']==prev['target_binding_inherited']['retained_btf_sha256']
registry=json.load(open(R/'registered-surface.json'))
summary=[]
for d in registry['targets']:
 groups={k:{f:v[f] for f in ['sets','unique_functions','not_resolved_in_vmlinux','hook_filters']} for k,v in d['groups'].items()}
 summary.append({'arch':d['arch'],'groups':groups})
rows=prev['producer_families']
updates={
'88-parser':' Current direct-edge correction: tcp_eat_skb returns on the parser flag (tcp_bpf.c:20-24). PASS sets bit0 at skmsg.c:1045 before enqueue/linearization; DROP clears at 1083 before tcp_eat_skb. Successful REDIRECT publishes through ingress_skb; backlog clears at 712 and teardown at 837. Thus the named fragment/destructor chain is not a direct call before those transitions. Missing: complete pre-setter header-escape and independent-alias exclusion, including trace callbacks and typed kfunc argument/effect closure; no claim that the local edge order closes it.',
'88-copy':' Current origin facts: __skb_clone sets sk=NULL, destructor=NULL, users=1 while sharing payload; alloc_skb_for_msg allocates a separate header and clears destructor. strparser detaches skb_head before rcv_msg. All 19 skb_head/skb_nextp spelling references are retained; the surviving skb_nextp interior reference needs its guarded-use/reset argument composed with callback reachability.',
'bulk-alias':' Current audit: INDIRECT_CALL_4 falls back to the stored function, so its four fast paths are not an exhaustive callback set. Target BTF identifies 13 built-in sk_buff-parameter destructor spelling candidates; the two accounting-only bodies sock_ofree and sock_rmem_free have no header write or external callback. The other bodies, indirect/copy assignments and module origins remain open. Kernel registration plus target-set membership yields built-in candidate supersets of 133 cgroup, 214 tracing and 97 sk_skb kfuncs on both targets; these are not live admission results. Missing: runtime/module binding where needed, hook filters, typed argument permission/effect closure and independent main-header references; no whole-family reclassification.'}
for row in rows:
 if row['id'] in updates:row['fact_and_obligation']+=updates[row['id']]
module=[]
for arch,a,b in [('x86',140,145),('arm64',156,195)]:
 p=S/f'kinsn/module/{arch}/bpf_{arch}_native_lab.c';ls=p.read_text().splitlines();module.append({'arch':arch,'path':str(p.relative_to(S)),'sha256':sha(p),'first':a,'last':b,'excerpt':'\n'.join(f'{i+1}: {ls[i]}' for i in range(a-1,b)),'scope':'Source effect inventory, not proof of identity with a retained guest module.'})
raw_names=['target_sets.py','registry.py','destructors.py','x86-target-sets.json','arm64-target-sets.json','registered-surface.json','destructor-candidates.json','destructor-bodies.json','destructor-writers.txt','fragment-header-writers.txt','strparser-header-refs.txt','native-module-registrations.txt','verification-module-paths.txt','retained-verdict-summary.txt','skb-nextp-global.txt'] + [r['request']+'.lookup.json' for r in records]
proof={'task':'pside30','time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'predecessor_receipt':'9e0de157c0','worktree_base':'a21ccb78734de30fcb43411d20c94b900f59b5ac','shared_head_observed':run(['git','rev-parse','HEAD']).strip(),'kernel_commit':run(['git','rev-parse','HEAD'],K).strip(),'source_evidence':windows,'source_matches_kernel_head':matches,'records':records,'producer_families':rows,'family_counts':dict(collections.Counter(x['status'] for x in rows)),'family_status_changes':[],'local_header_reference_fact':{'scope':'Direct skb_nextp field uses in the tracked source, not a complete header-escape proof.','fact':'After skb_head is detached at strparser.c:296, the next no-head iteration assigns a fresh head and resets skb_nextp at 183-185 before the existing-head append dereference at 203. strp_done uses skb_head, not skb_nextp. The stale interior field alone supplies no direct old-header publication in these source uses.'},'transition_effects':{'PASS':'Ingress bit0 precedes skb_linearize, skb_to_sgvec and ingress_msg publication. Later writes remain separate families.','DROP':'Redirect clear precedes tcp_eat_skb and sock_drop.','REDIRECT':'tcp_eat_skb immediately returns for parser-tagged input; successful path queues the header before worker clear. Error paths clear before drop.','scope':'Direct local order only; independent preexisting aliases and callbacks remain an open obligation.'},'target_binary_sets':[{'arch':x['arch'],'vmlinux':x['vmlinux'],'sha256':x['sha256'],'btf_sha256':x['btf_sha256'],'set8_count':len(x['set8']),'same_vmlinux_as_pside29':True} for x in sets],'registered_candidate_supersets':summary,'registered_candidate_scope':registry['scope'],'trace_callback_filter_fact':{'scope':'Named built-in source-filter exclusions for a non-LSM, non-session, non-iterator trace callback; not a complete runtime admission result.','candidate_count_before':214,'candidate_count_after':204,'excluded_sets':{'bpf_fs_kfunc_set_ids':7,'session_kfunc_set_ids':2,'bpf_sk_iter_kfunc_ids':1},'source':'fs/bpf_fs_kfuncs.c:368-374; kernel/trace/bpf_trace.c:3358-3367; net/core/filter.c:12563-12569'},'destructor_bodies':json.load(open(R/'destructor-bodies.json')),'closed_destructor_leaves':[{'name':'sock_ofree','fact':'Only socket accounting atomic_sub; no header assignment or external callback in the body.'},{'name':'sock_rmem_free','fact':'Only socket accounting atomic_sub; no header assignment or external callback in the body.'}],'destructor_inventory_scope':'13 built-in functions with a sk_buff argument selected by network destructor spelling and BTF, not a complete admitted-callback set. Indirect and copied assignments plus modules remain open.','native_module_source_effects':module,'raw_artifacts':[{'path':str(R/n),'sha256':sha(R/n)} for n in raw_names],'production_changes':0,'program_generations':0,'program_loads':0,'counts':prev['counts'],'background_jobs':[],'audit_script':str(R/'audit.py'),'audit_script_sha256':sha(R/'audit.py')}
assert proof['family_counts']=={'proved':6,'open':9}
proof['family_counts']['failing']=0
for r in records:
 lookup=json.load(open(R/(r['request']+'.lookup.json')));assert lookup['verdict']=='refused'
(R/'evidence.json').write_text(json.dumps(proof,indent=2)+'\n')
print('families',proof['family_counts'],'source windows',len(windows),'retained hashes',4*len(records),'generations=0 loads=0')
