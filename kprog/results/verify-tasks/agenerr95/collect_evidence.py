from pathlib import Path
import subprocess,json,re,hashlib,datetime
R=Path('/workspaces/repository'); RAW=Path('/workspaces/kprog-raw/agenerr95'); D=R/'kprog/results/verify-tasks/agenerr95'; D.mkdir(parents=True,exist_ok=True)
OLD=Path('/workspaces/kprog-raw/agenerr92'); records=json.loads((OLD/'records.json').read_text());request,record=next(iter(records.items()));obj=Path(record['B']);proof=obj.with_name('trusted_arm64.proof.o');context=Path(record['context']);T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
def run(argv):
 p=subprocess.run(list(map(str,argv)),cwd=R,capture_output=True,text=True,stdin=subprocess.DEVNULL,check=True);return p.stdout
lookup=json.loads(run(['python3',T/'vindex.py','lookup',obj,context]));assert lookup['match'] and lookup['verdict']=='refused'
summary=run(['python3',T/'vlog.py',record['log']]);assert '\tB26322\t' in summary and 'processed=16777217' in summary
s=run(['llvm-dwarfdump-18','--debug-info',obj]);labels=[]
for m in re.finditer(r'DW_TAG_label\n(.*?)(?=\n\s*\n|\Z)',s,re.S):
 t=m[1];name=re.search(r'DW_AT_name\s+\("(.*?)"\)',t);line=re.search(r'DW_AT_decl_line\s+\((\d+)\)',t);addr=re.search(r'DW_AT_low_pc\s+\((0x[0-9a-f]+)\)',t)
 if name and line and addr:labels.append(dict(label=name[1],line=int(line[1]),B_byte_offset=int(addr[1],16)))
lo=max((x for x in labels if x['line']<=58700),key=lambda x:x['line']);hi=min((x for x in labels if x['line']>58700),key=lambda x:x['line']);assert lo['label']=='arm64_l_4ae4' and lo['B_byte_offset']<=26322*8<hi['B_byte_offset']
s=run(['aarch64-linux-gnu-objdump','-dr',proof]);native=[]
for line in s.splitlines():
 m=re.match(r'\s*([0-9a-f]+):',line)
 if m and 0x4adc<=int(m[1],16)<=0x4af8:native.append(line.strip())
assert any('4ae4:' in x and 'ldr' in x for x in native)
evidence=dict(request=request,source_commit=record['source_commit'],verify_commit=record['verify_commit'],B_sha256=hashlib.sha256(obj.read_bytes()).hexdigest(),B_instruction=26322,B_byte_offset=26322*8,B_instruction_text='r7 = *(u64 *)(r10 - 0x8)',generated_C_line=58700,DWARF_preceding_label=lo,DWARF_next_label=hi,native_P_offset='0x4ae4',native_instruction='ldr x8, [x8]',native_nearby=native,processed=16777217,stack_depth=288,reason='processing limit',mapping_method='Retained B DWARF source line and label ranges, checked against retained native proof object disassembly.',next_step='Capture state visits once for this retained B using agenerr21 diagnose.py/analyze.py on arm64; histogram visits around B26322 and native P 0x4ae4, then choose a semantics-preserving change from that evidence. Preserve the indexed refusal and first-load only a different B.')
(D/'instruction-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n');(D/'vlog-summary.txt').write_text(summary)
pids={}
for pid in [412739,410694]:
 p=Path('/proc')/str(pid)/'cmdline';pids[str(pid)]=p.read_bytes().replace(b'\0',b' ').decode() if p.exists() else 'absent'
assert all(x=='absent' for x in pids.values())
collection=dict(collected_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),relay_response=Path('/workspaces/.agent-state/kprog-lanes/coordinator/spark-relay/res/agenerr94-2.out').read_text().strip(),relay_exit_code=Path('/workspaces/.agent-state/kprog-lanes/coordinator/spark-relay/res/agenerr94-2.rc').read_text().strip(),pipeline_done=(OLD/'pipeline.done').read_text().strip(),finalize_done=(OLD/'finalize.done').read_text().strip(),prior_receipt='8edbd3a694d72d3ea3518ac36ba1cac779d26890',archive=str(OLD/'agenerr92-000-result.tar.gz'),archive_sha256=hashlib.sha256((OLD/'agenerr92-000-result.tar.gz').read_bytes()).hexdigest(),index={k:lookup.get(k) for k in ['match','key','verdict','task','time','log']},PIDs=pids,new_generations=0,new_claims=0,new_loads=0,production_landed=False,candidate_saved='/workspaces/kprog-raw/worktrees-saved/kprog-agenerr92-20261206T044913Z')
(D/'collection.json').write_text(json.dumps(collection,indent=2)+'\n')
print('Evidence: indexed refusal; B26322 -> P0x4ae4; processed=16777217; pipeline complete; both PIDs absent.')
