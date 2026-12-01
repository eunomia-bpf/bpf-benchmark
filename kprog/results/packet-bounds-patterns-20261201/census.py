"""Inventory retained packet-offset refusals and manifest candidate patterns."""
from pathlib import Path
import sys,json,re,hashlib,subprocess
from collections import Counter
ROOT=Path('/workspaces/repository');HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'kprog/arm64/micro-prog'))
import generate_micro_sim_proofs as g
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
diagnosis=ROOT/'kprog/results/arm64-offstack-20261130/check4-packet-bounds-diagnosis.json'
arm=json.loads(diagnosis.read_text());arm_log=Path(arm['check4_input']['path'])
xfile=ROOT/'kprog/results/post-verdict-20261130/llc-helper-stopped-check.json'
xapp=json.loads(xfile.read_text())['apps']['cilium']
xlog=Path(xapp['run'])/'details/shim-logs/cilium__agent.post_rejit.log'
def parse_log(path):
 text=path.read_text();infos={}
 for m in re.finditer(r'jit-info original[^\n]*? id=(\d+) type=(\d+) name=(\S+) tag=([a-f0-9]+)',text):
  infos[int(m[1])]=dict(prog_type=int(m[2]),name=m[3],original_bpf_tag=m[4])
 decoder=json.JSONDecoder();rows=[]
 for m in re.finditer(r'kprog-verdict ([{])',text):
  row,_=decoder.raw_decode(text,m.start(1));row.update(infos.get(row['source_prog_id'],{}));rows.append(row)
 return rows
arm_rows=parse_log(arm_log)
assert len(arm_rows)==55
selected={'arm64':[v for v in arm_rows if 'offset is outside of the packet' in v.get('verification_error','')],
          'x86':[v for v in xapp['verdicts'] if 'offset is outside of the packet' in v.get('verification_error','')]}
assert {k:len(v) for k,v in selected.items()}=={'arm64':39,'x86':45}
stage=ROOT/'vendor/build/native-bpf/arm64/stage/cilium'
manifest=json.loads((stage/'manifest.json').read_text())
def register_shapes(body):
 # This ledger describes syntactic register propagation in the listing.
 # It is not used by the generator and is not a CFG/alias certificate.
 facts={};events=[];prior_calls=[]
 def reg(r):
  return r[1:] if re.fullmatch(r"[wx](?:[0-9]|[12][0-9]|30)",r) else r
 for i,insn in enumerate(body):
  op,args=insn.mnemonic,insn.operands
  old=facts.copy()
  if op in {'bl','blr'}:
   prior_calls.append(insn.reloc_symbol or insn.raw);facts.clear();continue
  if op in g.GPR_WRITE_OPS:
   for dest in args[:2] if op=='ldp' else args[:1]:facts.pop(reg(dest),None)
  if op=='ldp' and len(args)==3 and all(r.startswith('w') for r in args[:2]):
   mem=g.parse_mem(args,2)
   if mem.offset==112 and not mem.flags and mem.index=='ARM64_REG_NONE':
    facts[reg(args[0])]='len';facts[reg(args[1])]='data_len'
  if op in {'ldr','ldur'} and len(args)>=2:
   mem=g.parse_mem(args,1)
   if mem.offset==208 and args[0].startswith('x') and not mem.flags:facts[reg(args[0])]='data'
  if op=='mov' and len(args)==2 and reg(args[1]) in old:
   value=old[reg(args[1])]
   if value not in {'data','position','end'} or args[0].startswith('x'):facts[reg(args[0])]=value
  if op=='sub' and len(args)==3 and old.get(reg(args[1]))=='len' and old.get(reg(args[2]))=='data_len':
   facts[reg(args[0])]='headlen'
  if op=='add' and len(args)==3:
   left,right=old.get(reg(args[1])),old.get(reg(args[2]))
   if {left,right}=={'data','headlen'}:
    facts[reg(args[0])]='end'
    events.append(dict(pattern='computed_end',pc=hex(insn.addr),native=insn.raw,prior_calls=prior_calls.copy()))
   elif left in {'data','position'}:facts[reg(args[0])]='position'
  if op=='cmp' and len(args)==2 and i+1<len(body):
   following=None
   for later in body[i+1:]:
    if later.mnemonic.startswith('b.'):
     following=later;break
    if later.mnemonic in {'cmp','cmn','ccmp','ccmn','tst','adds','subs','ands','bics','bl','blr','b','br','ret'}:break
   if following is None or following.mnemonic not in {'b.cs','b.hs','b.cc','b.lo','b.hi','b.ls'}:continue
   left,right=old.get(reg(args[0])),old.get(reg(args[1]))
   if left=='headlen':
    events.append(dict(pattern='constant_headlen' if args[1].startswith('#') else 'register_headlen',
     pc=hex(insn.addr),native=insn.raw,prior_calls=prior_calls.copy()))
   if 'end' in {left,right} and ({left,right}&{'data','position'}):
    events.append(dict(pattern='computed_end_comparison',pc=hex(insn.addr),native=insn.raw,prior_calls=prior_calls.copy()))
 return events

patterns={}
for obj,symbol in sorted({(r['native_object'],r['symbol']) for r in manifest['objects'] if 'symbol' in r}):
 text=subprocess.check_output(['aarch64-linux-gnu-objdump','-dr','--disassemble='+symbol,str(stage/obj)],text=True)
 body=g.parse_flat_instructions(text);guards=[]
 for i,insn in enumerate(body[:-3]):
  if insn.mnemonic!='ldp' or len(insn.operands)!=3:continue
  try:mem=g.parse_mem(insn.operands,2)
  except (ValueError,KeyError):continue
  if mem.offset!=112 or not all(x.startswith('w') for x in insn.operands[:2]):continue
  sub,cmp,branch=body[i+1:i+4]
  if (sub.mnemonic=='sub' and sub.operands==(insn.operands[0],*insn.operands[:2]) and
      cmp.mnemonic=='cmp' and cmp.operands[0]==insn.operands[0] and branch.mnemonic in {'b.cs','b.hs','b.cc','b.lo','b.hi','b.ls'}):
   guards.append(dict(pc=hex(insn.addr),base=mem.base,threshold=cmp.operands[1],
    pattern='constant_headlen' if cmp.operands[1].startswith('#') else 'register_headlen',
    after_call=any(j.mnemonic in {'bl','blr'} for j in body[:i]),
    success_pc=branch.operands[0] if branch.mnemonic in {'b.cs','b.hs','b.hi'} else hex(branch.addr+4)))
 incoming={g.branch_target(i.operands[-1]) for i in body if i.mnemonic in {'b','bl','cbz','cbnz','tbz','tbnz'} or i.mnemonic.startswith('b.')}
 matched=g.entry_skb_headlen_branch(body,incoming)
 patterns[obj,symbol]=dict(object=obj,symbol=symbol,sha256=sha(stage/obj),headlen_guards=guards,register_shapes=register_shapes(body),entry_match=matched,
  register_compares=sum(i.mnemonic=='cmp' and len(i.operands)==2 and not i.operands[1].startswith('#') for i in body))
out=[]
for isa,rows in selected.items():
 for row in rows:
  candidates=[];unresolved=[]
  for entry in manifest['objects']:
   if entry['program']!=row['name'] or ('prog_type' in entry and entry['prog_type']!=row['prog_type']):continue
   if 'symbol' not in entry:unresolved.append(entry);continue
   record=patterns[entry['native_object'],entry['symbol']]
   if record not in candidates:candidates.append(record)
  labels=set()
  for c in candidates:
   for guard in c['headlen_guards']:labels.add(guard['pattern']+('_after_call' if guard['after_call'] else '_before_call'))
   if c['entry_match']:labels.add('entry_immediate_data_load')
   for event in c['register_shapes']:
    labels.add('listing_'+event['pattern'])
    if event['prior_calls']:labels.add('listing_guard_or_end_after_call')
  if not candidates:labels.add('manifest_symbol_unresolved')
  if not labels:labels.add('nonadjacent_or_non_headlen_guard_requires_request')
  log=row['verification_error']
  out.append(dict(isa=isa,source_prog_id=row['source_prog_id'],native_prog_id=row['native_prog_id'],
   prog_type=row.get('prog_type'),name=row.get('name'),tag=row.get('original_bpf_tag'),evidence=row['evidence'],
   verifier_tail=log.splitlines()[-10:],verifier_sha256=hashlib.sha256(log.encode()).hexdigest(),
   public_data_end_seen=bool(re.search(r'\*\(u32 \*\)\(r\d+ \+80\)',log)),
   candidate_patterns=sorted(labels),candidates=candidates,unresolved_manifest_rows=unresolved,
   identity_scope='Exact run source ID/tag; current manifest candidates by exact program field. Multiple objects/source_map_prefixes are not disambiguated by truncated kernel name. No historical full-request identity inferred.'))
summary={isa:dict(refusals=len(rows),type_counts=dict(Counter(r.get('prog_type') for r in rows)),
 pattern_membership=dict(Counter(p for r in out if r['isa']==isa for p in r['candidate_patterns'])),
 ambiguous_or_unresolved=sum(len(r['candidates'])!=1 or bool(r['unresolved_manifest_rows']) for r in out if r['isa']==isa)) for isa,rows in selected.items()}
report=dict(inputs={str(p):sha(p) for p in [diagnosis,arm_log,xfile,xlog,stage/'manifest.json']},
 summary=summary,rows=out,reader_sha256=sha(Path(__file__)),register_shape_scope='Linear syntactic register facts only; may cross joins. Diagnostic membership, never a generator admission condition or historical request identity.',scope='All 39 ARM and 45 x86 retained refusals, identity/error tails preserved. Pattern memberships overlap and describe explicit current-native manifest candidates, not exact lost historical requests. Nonadjacent/dynamic/computed end guards and helper/tail epochs remain open where not matched. No target execution or root change.')
(HERE/'census.json').write_text(json.dumps(report,indent=2)+'\n')
lines=['isa\tsource_id\tnative_id\tname\ttag\tpatterns\tcandidates\tunresolved_rows']
for r in out:lines.append('\t'.join(map(str,[r['isa'],r['source_prog_id'],r['native_prog_id'],r['name'],r['tag'],','.join(r['candidate_patterns']),','.join(c['object']+':'+c['symbol'] for c in r['candidates']),len(r['unresolved_manifest_rows'])])))
(HERE/'census.tsv').write_text('\n'.join(lines)+'\n')
print(json.dumps(summary))
