import bisect, collections, csv, hashlib, json, struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
RAW=Path('/workspaces/kprog-raw/xtetlimit116')
OLD=Path('/workspaces/kprog-raw/xtetlimit115')
H=OLD/'diagnostic/histogram.json'
M=OLD/'native-btf-map.json'
B=Path('/workspaces/kprog-raw/xtetlimit114/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX/trusted_x86.bpf.o')
h=json.loads(H.read_text());m=json.loads(M.read_text())
records=sorted(m['B_to_P'],key=lambda r:r['B'])
native=[r for r in records if 'P' in r];indices=[r['B'] for r in native]
with B.open('rb') as f:
 e=ELFFile(f);code=e.get_section_by_name('kprobe/trusted').data()
assert hashlib.sha256(B.read_bytes()).hexdigest()==h['B_sha256']
classes=collections.Counter();groups=collections.Counter();by_site=collections.defaultdict(collections.Counter)
visited=collections.defaultdict(set);rows=[]
for b_s,c in h['all_B_counts'].items():
 b=int(b_s);k=bisect.bisect_right(indices,b)-1
 if k<0: continue
 p=native[k]['P']
 if not 0x1d00<=int(p,16)<=0x2400: continue
 op,regs,off,imm=struct.unpack_from('<BBhi',code,b*8)
 dst=regs&15;src=regs>>4;cl=op&7
 if cl==1: category='frame_load' if src==10 else 'other_load'
 elif cl in (2,3): category='frame_store' if dst==10 else 'other_store'
 elif cl in (5,6): category='control'
 elif cl in (4,7): category='arithmetic_or_move'
 elif cl==0: category='immediate_load'
 else: category='other'
 classes[category]+=c;by_site[p][category]+=c;visited[p].add(b)
for s in h['sites']:
 ns=s['native'];assert len(ns)==1
 i=ns[0];mn=i['mnemonic'];ops=i['operands'];s=dict(s)
 category=('native_stack_load' if mn=='mov' and len(ops)==2 and '[rsp' in ops[1]
           else 'native_other_load' if mn.startswith('mov') and len(ops)==2 and '[' in ops[1]
           else 'native_store' if mn=='mov' and '[' in ops[0]
           else 'native_compare' if mn in ('cmp','test')
           else 'native_boolean' if mn.startswith('set') or mn in ('and','or','xor')
           else 'native_control' if mn.startswith('j') else 'native_other')
 groups[category]+=s['visits']
 s.update(category=category,captured_distinct_B=len(visited[s['P']]),generated_categories=dict(by_site[s['P']]))
 rows.append(s)
assert sum(classes.values())==h['region_visits']==sum(s['visits'] for s in rows)
majority=[]
for s in rows:
 majority.append(s['P'])
 if s['cumulative_region_fraction']>=.5:break
summary={k:v for k,v in h.items() if k not in ('sites','all_native_counts','all_B_counts','top_B_states')}
summary.update(region_native_sites=len(rows),generated_categories=dict(classes),native_categories=dict(groups),majority_region_sites=majority,majority_region_visits=sum(s['visits'] for s in rows[:len(majority)]),sites=rows,input_sha256={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [H,M,B]})
(RAW/'regional-evidence.json').write_text(json.dumps(summary,indent=2)+'\n')
with (RAW/'native-region-counts.tsv').open('w') as f:
 w=csv.writer(f,delimiter='\t');w.writerow(['P','captured_visits','direct_btf_visits','region_fraction','cumulative_fraction','distinct_B','native_category','native_instruction'])
 for s in rows:
  i=s['native'][0];w.writerow([s['P'],s['visits'],s['direct_btf_visits'],format(s['region_fraction'],'.8f'),format(s['cumulative_region_fraction'],'.8f'),s['captured_distinct_B'],s['category'],i['mnemonic']+' '+', '.join(i['operands'])])
print(json.dumps({k:summary[k] for k in ['region_native_sites','region_visits','generated_categories','native_categories','majority_region_visits','majority_region_sites']},indent=2))
