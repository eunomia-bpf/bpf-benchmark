import collections,csv,json,pathlib,subprocess,sys
work=pathlib.Path('/var/tmp/kprog-worktrees/kprog-cxa-event18');sys.path[:0]=[str(work/'kprog'),str(work/'kprog/verify')];from test_arm64_counted_loops import G
from verifier_shaping import arm64_split_copy_tail_entries
raw=pathlib.Path('/workspaces/kprog-raw/cxa-shapes23');scratch=pathlib.Path('/var/tmp/kprog-tmp/cxa-shapes23');rows=list(csv.reader(open('/workspaces/kprog-raw/verify-arm64-20261202/requests.tsv'),delimiter='\t'));index=list(csv.DictReader(open('/workspaces/kprog-raw/coordinator/vindex.tsv'),delimiter='\t'));accepted={r['request']for r in index if r['verdict']=='accepted'};groups=collections.defaultdict(list)
for r in rows:
 if r[3]and r[0]+'-'+r[2]not in accepted:groups[r[3]].append(r)
records=[]
for name,twins in sorted(groups.items(),key=lambda pair:-len(pair[1])):
 row=twins[0];key=row[0]+'-'+row[2];proof=None
 for verdict in reversed(index):
  if verdict['request']!=key:continue
  obj=pathlib.Path(verdict['object']);candidate=obj.parent/'trusted_arm64.proof.o'
  if candidate.exists():proof=candidate;break
  if candidate.with_suffix('.o.zst').exists():proof=candidate.with_suffix('.o.zst');break
 record={'entry':name,'twin_multiplier':len(twins),'request':key,'proof':str(proof)if proof else None}
 if proof is None:record['status']='saved proof absent';records.append(record);continue
 actual=proof
 if proof.suffix=='.zst':
  actual=scratch/'trusted_arm64.proof.o'
  with actual.open('wb')as out:subprocess.run(['zstd','-dc',str(proof)],stdout=out,check=True)
 text=subprocess.check_output(['aarch64-linux-gnu-objdump','-dr',str(actual)],text=True);(raw/(row[2]+'.native.log')).write_text(text);insns=G.parse_flat_instructions(text);pred={}
 for i in insns:
  if (i.mnemonic in {'b','bl','tbnz','tbz','cbz','cbnz'}or i.mnemonic.startswith('b.'))and not i.reloc_symbol:pred.setdefault(G.branch_target(i.operands[-1]),set()).add(i.addr)
 changes=arm64_split_copy_tail_entries(insns,isa=G,incoming=set(pred),predecessors=pred)
 record.update(status='analyzed',native_instructions=len(insns),split_tail_entries=[hex(insns[n].addr)for n in changes]);records.append(record);print(name,len(twins),record['split_tail_entries'],flush=True)
 if actual!=proof:actual.unlink()
(raw/'coverage.json').write_text(json.dumps({'source_commit':'eabbbd789d7761fbc3cc506521090acfee886f02','scope':'saved proofs of requests without retained acceptance; no B generation or checker load','programs':records},indent=2)+'\n');scratch.rmdir()
