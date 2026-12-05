from pathlib import Path
import subprocess,json,hashlib,datetime,collections
S=Path('/workspaces/repository'); K=S/'vendor/linux-framework'; R=Path('/workspaces/kprog-raw/pside29'); W=Path('/var/tmp/kprog-worktrees/kprog-pside29')
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def run(args,cwd=S):
 p=subprocess.run(args,cwd=cwd,stdin=subprocess.DEVNULL,capture_output=True,text=True)
 return {'rc':p.returncode,'stdout':p.stdout,'stderr':p.stderr}
prev=json.loads(Path('/workspaces/kprog-raw/pside28/evidence.json').read_text())
ranges=[('include/linux/types.h',204,206),('include/linux/skbuff.h',920,929),('include/linux/poison.h',9,24),('include/linux/list.h',101,112),('include/linux/list.h',146,153),('include/linux/list.h',200,215),('include/linux/list.h',217,235),('include/net/tcp.h',2162,2179),('include/net/tcp.h',2259,2269),('net/core/skbuff.c',604,650),('net/core/skbuff.c',931,937),('net/core/skbuff.c',1105,1129),('net/core/skbuff.c',1175,1204),('net/core/skbuff.c',1223,1241),('net/core/skbuff.c',1287,1306),('net/core/skbuff.c',1729,1765),('net/core/skbuff.c',1818,1897),('net/core/skbuff.c',1911,1914),('net/core/skbuff.c',1956,1964),('net/core/skbuff.c',2001,2085),('net/core/skbuff.c',2131,2144),('net/core/skbuff.c',2297,2378),('net/core/skbuff.c',2869,2994),('include/linux/skbuff.h',1869,1887),('include/linux/skbuff.h',3394,3408),('drivers/net/xen-netback/netback.c',1283,1320),('drivers/vhost/net.c',390,420),('io_uring/notif.c',43,110)]
windows=[];matches={}
for f,a,b in ranges:
 p=K/f;ls=p.read_text().splitlines();windows.append({'path':f,'first':a,'last':b,'source_sha256':sha(p),'excerpt':'\n'.join(f'{i+1}: {ls[i]}' for i in range(a-1,b))})
 if f not in matches:
  q=run(['git','show','HEAD:'+f],K);matches[f]=q['rc']==0 and hashlib.sha256(q['stdout'].encode()).hexdigest()==sha(p)
assert all(matches.values()),matches
inventories={}
for name,pat in [('anchor','tcp_tsorted_anchor'),('anchor_unlink','tcp_rtx_queue_unlink_and_free('),('ubuf_ops','struct ubuf_info_ops')]:
 q=run(['git','grep','-n','-F',pat,'--',':(exclude)tools'],K);assert q['rc']==0;inventories[name]=q['stdout'].splitlines();(R/(name+'-inventory.txt')).write_text(q['stdout'])
records=[]
for old in prev['records']:
 d={k:old[k] for k in ['request','arch','object','context','log','P_object','P_entry_disassembly','B_refusal_excerpt','generation_source','verify_source_commit']}
 d['hashes']={k:sha(d[v]) for k,v in [('P_sha256','P_object'),('B_sha256','object'),('context_sha256','context'),('log_sha256','log')]};d['hashes_match_pside28']=d['hashes']==old['hashes'];assert d['hashes_match_pside28'];records.append(d)
executables=[]
for arch in ['arm64','x86']:
 p=Path('/workspaces/.agent-state/kprog-ck/build-'+arch+'/vmlinux');txt=R/(arch+'-list-valid.txt');s=txt.read_text()
 assert '__list_del_entry_valid_or_report' in s
 if arch=='arm64':
  assert all(x in s for x in ['#0x100','#0xdead, lsl #48','#0x22'])
  assert sha(p)==prev['target_binding']['arm64_vmlinux_sha256']
 else:assert all(x in s for x in ['0xdead000000000100','0xdead000000000122'])
 executables.append({'arch':arch,'vmlinux':str(p),'sha256':sha(p),'disassembly':str(txt),'disassembly_sha256':sha(txt),'LIST_POISON1':'0xdead000000000100','LIST_POISON2':'0xdead000000000122','scope':'Constants bound to named target vmlinux; no assertion of full old guest-image identity beyond predecessor retained-BTF binding.'})
rows=prev['producer_families']
for r in rows:
 if r['id']=='88-list':
  r['status']='proved';r['fact_and_obligation']='Producer-local exclusion, matching the scope of 88-zero/dst/redirect: tcp_tsorted_anchor.next overlays _skb_refdst at 88 (skbuff.h:920-929; list_head next first, types.h:204-206). INIT/add/move/del_init install aligned list_head pointers. list_del installs LIST_POISON1, whose low32 is 0x100 in both named target executable disassemblies. Thus the immediate u32 is neither 2 nor 10. No entry-ownership exclusion is needed for this local write result. Future overwrite/copy/restore and indirect publication remain in 88-restore, 88-copy, 88-parser and bulk-alias; this row does not close those histories.'
 if r['id']=='88-parser':
  r['fact_and_obligation']+=' New: __pskb_pull_tail calls pskb_expand_head with GFP_ATOMIC (2881-2882), may consume fragment headers (2950-2952), and calls skb_zcopy_clear on the live main header (2991-2992). Expansion calls skb_copy_ubufs through orphan_frags, or release_data on cloned storage. Four ubuf_info completion implementations inventoried; vhost/Xen ignore skb; io_uring uses it only as a presence test and recursively passes it to the same completion; core completion derives a separately allocated notification header through uarg. These local facts do not close prior external references, release trace callbacks, destructors or target-admitted kfunc effects.'
 if r['id']=='bulk-alias':
  r['fact_and_obligation']+=' New: kmalloc_reserve expansion receives NULL as its skb argument (2315), so its pfmemalloc writes cannot target that header via this parameter. skb_clone_fraglist retains references to child headers (931-936). release_data can release child headers via kfree_skb_list_reason (1125-1126), which reaches trace callbacks and skb_release_head_state destructors (1175-1203,1223-1241,1287-1306). skb_headers_offset_update writes inner_transport_header even when offset is zero (2131-2143); this is a typed metadata write, not socket provenance. Notification header allocation and recovery are skbuff.c:1729-1765; error-queue callbacks can receive that notification header, not the live packet through this argument.'
proof={'task':'pside29','time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'predecessor_receipt':'ed56efe3e2','worktree_base':run(['git','rev-parse','HEAD'],W)['stdout'].strip(),'kernel_commit':run(['git','rev-parse','HEAD'],K)['stdout'].strip(),'source_evidence':windows,'source_matches_kernel_head':matches,'inventories':inventories,'records':records,'producer_families':rows,'family_counts':dict(collections.Counter(r['status'] for r in rows)),'executable_poison_evidence':executables,'target_binding_inherited':prev['target_binding'],'open_family_order':[{'id':'168-protocol','direct_constructor_lines':17,'start':'include/linux/skbuff.h:2956-2972'},{'id':'168-tailroom','direct_constructor_lines':20,'start':'include/linux/skbuff.h:2935-2954'},{'id':'168-transport','direct_constructor_lines':49,'start':'include/linux/skbuff.h:2974-3022 and net/core/skbuff.c:2131-2144'},{'id':'88-restore','direct_constructor_lines':None,'start':'pside25 sorted-save-restore.txt and destination-restore.txt'},{'id':'168-mark','direct_constructor_lines':None,'start':'pside27 word168.txt; earlier attached-program writes'},{'id':'88-copy','direct_constructor_lines':None,'start':'skbuff.c:1555-1667 and strparser.c:88-218'},{'id':'168-copy','direct_constructor_lines':None,'start':'skbuff.c:1555-1667'},{'id':'88-parser','direct_constructor_lines':None,'start':'this receipt indirect edges; skmsg.c:1030-1089'},{'id':'bulk-alias','direct_constructor_lines':None,'start':'kfunc registration filtering, release trace and destructor edges'}],'order_scope':'First three measured direct constructor spans; None means transitive write-capable size remains unbounded, not measured zero. These rows still need joint-entry closure.','production_changes':0,'program_generations':0,'program_loads':0,'counts':prev['counts'],'background_jobs':[],'audit_script':str(R/'audit.py'),'audit_script_sha256':sha(R/'audit.py')}
(R/'evidence.json').write_text(json.dumps(proof,indent=2)+'\n')
print('families',proof['family_counts'],'source windows',len(windows),'source files',len(matches),'retained digests',4*len(records),'generations=0 loads=0')
