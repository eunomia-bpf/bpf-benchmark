from pathlib import Path
import gzip, hashlib, json, re, shutil, struct, subprocess
from elftools.elf.elffile import ELFFile
raw=Path('/workspaces/kprog-raw/aframe121')
prior=Path('/workspaces/kprog-raw/aframe120')
request='arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY'
obj=prior/'gen-specialized'/request/'trusted_arm64.bpf.o'
proof=obj.with_name('trusted_arm64.proof.o')
log=prior/'result'/(request+'.log.gz')
candidate=json.loads((prior/'candidate.json').read_text())
index=json.loads((prior/'index-add.json').read_text())
identity=json.loads((prior/'result/identity.json').read_text())
assert index['added'] and index['verdict']=='refused'
for name,value in [('generation.rc','0'),('load-next.rc','0'),('claim.rc','1'),('worktree-drop.rc','0')]:
    assert (prior/name).read_text().strip()==value
assert (prior/'bsame.txt').read_text().startswith('different:')
assert (prior/'postprocess.done').exists()
assert not Path('/var/tmp/kprog-worktrees/kprog-aframe120').exists()
assert hashlib.sha256(obj.read_bytes()).hexdigest()==identity['B_sha256']
assert identity['source_commit']==candidate['source_commit']
assert json.loads((prior/'load-summary.json').read_text())['result']['status']=='refused'
with obj.open('rb') as f:
    elf=ELFFile(f)
    b=elf.get_section_by_name('.BTF').data()
    h=struct.unpack_from('<HBBIIIII',b)
    strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
    def string(n): return strings[n:strings.index(0,n)].decode()
    ext=elf.get_section_by_name('.BTF.ext').data()
    h=struct.unpack_from('<HBBIIIIIII',ext)
    off,end=h[3]+h[6],h[3]+h[6]+h[7]
    size=struct.unpack_from('<I',ext,off)[0]; off+=4
    records=[]
    while off<end:
        section,n=struct.unpack_from('<II',ext,off); off+=8
        for _ in range(n):
            ins,file,line,col=struct.unpack_from('<IIII',ext,off); off+=size
            if string(section)=='kprobe/trusted':
                records.append(dict(B=ins//8,file=string(file),text=string(line),line=col>>10))
mapping=[r for r in records if r['B']<=10299][-1]
assert mapping['B']==10298 and '0x2dbc, 0x2dd4' in mapping['text']
def excerpt(command,low,high,base):
    text=subprocess.check_output(command,text=True,stdin=subprocess.DEVNULL)
    result=[]
    for line in text.splitlines():
        m=re.match(r'\s*([0-9a-f]+):',line)
        if m and low<=int(m[1],base)<=high: result.append(line.strip())
    return result
bytecode=excerpt(['/usr/bin/llvm-objdump-18','-d','--no-show-raw-insn',str(obj)],10294,10305,10)
native=excerpt(['aarch64-linux-gnu-objdump','-dr',str(proof)],0x2da8,0x2dd4,16)
assert any(line.startswith('2dbc:') and 'tbz' in line for line in native)
lines=gzip.open(log,'rt').read().splitlines()
stop=next(i for i,s in enumerate(lines) if s.startswith('10299:'))
tail=lines[stop:]
assert any('Processed 16777217 insn' in s for s in tail)
assert any('stack depth 448' in s for s in tail)
processes=[]
for name in ['generation.pid','load-server.pid']:
    pid=int((prior/name).read_text()); cmd=Path('/proc')/str(pid)/'cmdline'
    assert not cmd.exists() or not cmd.read_bytes()
    processes.append(dict(pid_file=name,pid=pid,state='exited'))
saved=(prior/'worktree-drop.log').read_text().splitlines()[0].removeprefix('saved ')
assert Path(saved).exists()
for commit in ['cc0e470791','2364676b67']:
    assert subprocess.run(['git','merge-base','--is-ancestor',commit,'origin/master'],cwd='/workspaces/repository',stdin=subprocess.DEVNULL).returncode==1
next_step=('Run one agenerr21 arm64 state diagnostic for this exact retained B at '+str(obj)+', preserving its indexed refusal. Histogram instruction visits and register dimensions around B10299/P0x2dbc, the adjacent P0x2db8 sign test, and native copy/fill tail paths. Use the measured growing state dimension to select the next faithful lowering change. Restore saved candidate 2364676b67 through wt.sh only when source work starts; compare changed B and claim/load only an unindexed changed B once.')
evidence=dict(request=request,application='tracee',source_commit=candidate['source_commit'],verification_tool_commit=candidate['verification_tool_commit'],B_sha256=identity['B_sha256'],B_digest=index['B_digest'],indexed_key=index['key'],verify_b_sha256=identity['verify_b_sha256'],verdict='refused',processed=16777217,limit=16777216,stack_bytes=448,max_states_per_insn=60,total_states=1107648,peak_states=207244,stopping_instruction=10299,bytecode_excerpt=bytecode,checker_stop=tail,nearest_preceding_BTF_line=mapping,native_region='P0x2dbc: tbz x2, #63, 0x2dd4',native_excerpt=native,mapping_scope='B10299 copies r7 to r1 in the lowering of the P0x2dbc sign-bit test; it is not a distinct native operation.',measured_cause='Stock checker processing limit reached. The ordinary log does not identify the growing state dimension.',action='Candidate saved and worktree dropped after refusal; no production landing.',saved_worktree=saved,before=dict(accepted=0,refused=1),after=dict(accepted=0,refused=1),new_generations=0,new_claims=0,new_ordinary_loads=0,new_diagnostics=0,predecessor_processes=processes,background_jobs=[],next_step=next_step)
(raw/'instruction-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
receipt=Path('/workspaces/repository/kprog/results/verify-tasks/aframe121')
receipt.mkdir(parents=True,exist_ok=False)
for name in ['bsame.txt','claim.json','claim.rc','generation.rc','load-next.rc','load-summary.json','index-add.json','postprocess.done','worktree-drop.log','worktree-drop.rc','verdict-summary.txt','candidate.json']:
    shutil.copy2(prior/name,receipt/name)
for name in ['identity.json',request+'.json']:
    shutil.copy2(prior/'result'/name,receipt/name)
shutil.copy2(log,receipt/log.name)
for name in ['instruction-evidence.json','record.py']:
    shutil.copy2(raw/name,receipt/name)
relay=Path('/workspaces/.agent-state/kprog-lanes/coordinator/spark-relay/res')
for suffix in ['out','rc']:
    shutil.copy2(relay/('aframe120-1.'+suffix),receipt/('relay.'+suffix))
readme=f'''aframe121: completed arm64 Tracee candidate verdict

Named request: {request}. Tracee cohort before: 0 accepted / 1 refused; after: 0 accepted / 1 refused. Other applications: zero generations and loads in this task; application totals remain with the coordinator census.

Candidate source and verification commit {candidate['source_commit']} produced a B different from aframe116/gen-combined. Generation and load-next exited 0; claim exit 1 reserved the first load. Spark relay aframe120-1 exited 0. The completed load refused B at 2364676b67 at the processing limit: 16,777,217 processed instructions (limit 16,777,216), 448-byte stack frame, 60 maximum states per instruction, 1,107,648 total states and 207,244 peak states. postprocess.done and index-add.json record the refusal under key {index['key']}. B file SHA256: {identity['B_sha256']}.

The stopping instruction is B10299, r1 = r7. Its nearest preceding BTF line is B10298, generated C line {mapping['line']}, ARM64_SIM_A64_TBZ on X2 bit 63 from P0x2dbc to P0x2dd4. The retained native proof object confirms P0x2dbc: tbz x2, #63, 0x2dd4. B10299 belongs to this branch lowering rather than a separate native operation. instruction-evidence.json retains the bytecode, BTF mapping, native excerpt, checker tail and object identity. The processing limit is measured; the ordinary log does not identify the growing state dimension.

Candidate commits cc0e470791 (Specialize arm64 copy tails at immediate native offsets) and 2364676b67 (Compare native tail immediates by numeric value) remain saved at {saved}. worktree-drop.rc is 0; the worktree is absent. Neither candidate is an ancestor of origin/master. No production change landed. The predecessor's 600 effect cases and frontend checks remain recorded in aframe120.

This task read the completed output: zero new generations, claims, ordinary loads or diagnostics. The predecessor generation and transfer server have exited. No background job remains from this task. Raw output stays at /workspaces/kprog-raw/aframe120; this receipt's evidence is at /workspaces/kprog-raw/aframe121. No timing or paper work was performed.

Exact next step: {next_step}

The assigned verdict-recording step is complete. The remaining compiler issue is the stock checker's processing limit for this request.
'''
for path in [raw/'README.md',receipt/'README.md',raw/'result.md',Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/aframe121/result.md')]:
    path.write_text(readme)
(raw/'receipt-message.txt').write_text('Record arm64 Tracee copy-tail candidate processing-limit verdict\n')
print('Recorded refusal: B10299 / P0x2dbc, processed 16777217, stack 448; receipt files:',len(list(receipt.iterdir())))
