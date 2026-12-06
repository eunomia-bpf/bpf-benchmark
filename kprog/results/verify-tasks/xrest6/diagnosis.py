import csv,gzip,hashlib,json,re,struct,subprocess,sys
from pathlib import Path
from elftools.elf.elffile import ELFFile
ROOT=Path('/workspaces/repository'); RAW=Path('/workspaces/kprog-raw/xrest6'); TOOLS=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
posts=['post-PuYq2a','post-a8QccF','post-e5xyPj','post-jh6Quu','post-m1VTfF']
prior=json.loads((ROOT/'kprog/results/verify-tasks/xscalarmem17/evidence.json').read_text())
records=json.loads(Path('/workspaces/kprog-raw/xrest1/records.json').read_text())
rows=list(csv.DictReader((ROOT/'kprog/results/verify-tasks/xrest1/programs.tsv').open(),delimiter='\t'))
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def cmd(args): return subprocess.run(args,capture_output=True,text=True,stdin=subprocess.DEVNULL)
def excerpt(lines,a,b): return [{'line':i+1,'text':lines[i]} for i in range(a-1,b)]
results=[]
for post in posts:
 r=next(r for r in records if r['post']==post); row=next(x for x in rows if x['request']==post)
 obj=Path(r['object']); proof=obj.parent/'trusted_x86.proof.o'; site=prior['sites']['post-e5xyPj' if post in ['post-e5xyPj','post-m1VTfF'] else 'post-PuYq2a']
 context=json.load(open(r['context'])) if r.get('context') else json.loads(r['latest']['context']); context['request']=r['row'][0]+'-'+post
 cp=RAW/(post+'.context.json'); cp.write_text(json.dumps(context,indent=2)+'\n')
 lookup=cmd([sys.executable,str(TOOLS/'vindex.py'),'lookup',str(obj),str(cp)])
 assert lookup.returncode==0,(post,lookup.stderr)
 verdict=json.loads(lookup.stdout); assert verdict['verdict']=='refused'
 (RAW/(post+'.lookup.json')).write_text(json.dumps(verdict,indent=2)+'\n')
 comparison=cmd([sys.executable,str(TOOLS/'bsame.py'),verdict['object'],str(obj)])
 (RAW/(post+'.comparison.txt')).write_text(comparison.stdout+comparison.stderr)
 assert comparison.returncode==0 and comparison.stdout.startswith('same'),(post,comparison.stdout)
 dis=cmd(['/usr/lib/llvm-18/bin/llvm-objdump','-dr','--no-show-raw-insn','-M','intel',str(proof)])
 assert dis.returncode==0; (RAW/(post+'.native.txt')).write_text(dis.stdout)
 native={int(m[1],16):m[2].strip() for l in dis.stdout.splitlines() if (m:=re.match(r'^\s*([a-f0-9]+):\s+(.*)',l))}
 variant=post in ['post-e5xyPj','post-m1VTfF']; p=0xdcd if variant else 0xc96; load=p-7; high=p-2; call=p-12
 assert native[p]=='div\tecx'; assert native[high]=='xor\tedx, edx'; assert 'movzx\tecx, word ptr [' in native[load] and '+ 0x4]' in native[load]
 b=int(row['B'][1:]); objf=obj.open('rb'); elf=ELFFile(objf)
 secs=[s for s in elf.iter_sections() if s['sh_flags']&4 and s.name!='.text']; assert len(secs)==1
 sec=secs[0]; data=sec.data()
 instructions=[{'B':i,'bytes':data[i*8:(i+1)*8].hex(),'fields':struct.unpack('<BBhi',data[i*8:(i+1)*8])} for i in range(b-7,b+1)]
 assert instructions[-1]['fields']==(0x7b,0,0,0)
 assert instructions[-2]['fields']==(0xb7,0,0,0)
 assert instructions[-3]['fields']==(0x56,1,3,0)
 assert instructions[1]['fields'][0]==0x69
 objf.close()
 log=Path(verdict['log']); text=gzip.open(log,'rt').read() if log.suffix=='.gz' else log.read_text()
 assert "R0 invalid mem access 'scalar'" in text
 proc=int(re.search(r'processed (\d+) insns',text)[1]); assert proc==int(row['processed'].split('=')[1])
 vlog=cmd([sys.executable,str(TOOLS/'vlog.py'),str(log)]); (RAW/(post+'.vlog.txt')).write_text(vlog.stdout)
 assert '\tB'+str(b)+'\t' in vlog.stdout
 art=json.loads((obj.parent/'artifacts.json').read_text()); service=next(m for m in art['maps'] if m['name']=='cilium_lb4_services_v2')
 assert service['value_size']==12 and service['map_flags']==128 and service['map_type']==1
 reg='r15' if variant else 'r13'
 guards=[{'P':hex(i),'instruction':s,'next_instruction':native.get(i+6)} for i,s in native.items() if s==f'cmp\tword ptr [{reg} + 0x4], 0x0' and i<load]
 assert guards
 result={'request':post,'application':'cilium','classification':'native division-fault arm; no lost pointer type at reported site','B':str(obj),'B_sha256':sha(obj),'B_section':sec.name,'B_instructions':instructions,'native_proof':str(proof),'native_proof_sha256':sha(proof),'P_instructions':{hex(i):native[i] for i in [call,load,high,p]},'prior_nonzero_tests':guards,'map':service,'generation_commit':r['source_commit'],'verdict_generation_commit':row['verdict_generation_commit'],'verdict':'refused','first_refusal':b,'processed':proc,'retained_log':str(log),'retained_log_sha256':sha(log),'retained_verdict':verdict,'comparison':comparison.stdout.strip(),'previous_generated_source':site['source_excerpt'],'new_generations':0,'new_loads':0}
 results.append(result)
 print(post,'refused','processed='+str(proc),'B'+str(b))
header=ROOT/'kprog/x86/x86_sim_local_bpf.h'; hlines=header.read_text().splitlines()
source_specs={'kprog/x86/x86_sim_local_bpf.h':[(3003,3021),(3624,3630)],'vendor/repos/cilium/bpf/lib/lb.h':[(275,282),(1889,1900),(2165,2169)],'vendor/linux-framework/include/uapi/linux/bpf.h':[(1415,1428)]}
sources={}
for path,ranges in source_specs.items():
 p=ROOT/path; lines=p.read_text().splitlines(); sources[path]={'sha256':sha(p),'excerpts':[excerpt(lines,a,b) for a,b in ranges]}
report={'inspection_commit':cmd(['git','-C',str(ROOT),'rev-parse','HEAD']).stdout.strip(),'requests':results,'source_evidence':sources,'scope':'Retained-object measured-cause diagnosis; no generator or native program change. No claim or load.','interpretation':'P divides a fresh scalar service count; it does not dereference an integer address at this site. R0=0 is the generated encoding of the native division fault. The retained state admits a zero divisor. An earlier count check refers to an earlier load; this diagnosis establishes no stability or nonzero contract for the later load. Genuine semantic refusals remain declined.'}
(RAW/'instruction-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
