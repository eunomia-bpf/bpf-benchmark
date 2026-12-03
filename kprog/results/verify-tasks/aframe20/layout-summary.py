import sys,pathlib,subprocess,json,hashlib
W=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);sys.path.insert(0,str(W/'kprog/arm64/micro-prog'))
import generate_micro_sim_proofs as d,arm64_abi as a
proof=next(pathlib.Path('/var/tmp/kprog-tmp/aframe18').glob('*3JT6pR/cache/.build-*/generated/trusted_arm64.proof.o'))
ins=d.parse_flat_instructions(subprocess.check_output(['aarch64-linux-gnu-objdump','-dr',str(proof)],stdin=subprocess.DEVNULL,text=True))
reads=set();accesses={};lo,hi,payload=a.collect_layout(ins,d.indirect_targets(ins),d,reads,accesses)
bias=((-min(0,lo)+7)//8)*8;size=max(8,((bias+max(0,hi)+7)//8)*8);words={i*8-bias for i in range((size+7)//8) if None in reads or i*8-bias in reads};cells=a.color_stack_words(accesses,words)
record=dict(request='post-3JT6pR',source_commit=subprocess.check_output(['git','-C',str(W),'rev-parse','HEAD'],text=True).strip(),proof=str(proof),proof_sha256=hashlib.sha256(proof.read_bytes()).hexdigest(),stack_min=lo,stack_max=hi,payload=payload,read_count=len(reads),unknown_reads=None in reads,unknown_accesses=[hex(pc) for pc,v in accesses.items() if None in v['reads'] or None in v['writes']],read_offsets=sorted(p for p in reads if p is not None),cell_count=max(cells.values(),default=-1)+1,cells=cells)
out.write_text(json.dumps(record,indent=2)+'\n');print(json.dumps({k:v for k,v in record.items() if k not in {'cells','read_offsets','payload','unknown_accesses'}}))
