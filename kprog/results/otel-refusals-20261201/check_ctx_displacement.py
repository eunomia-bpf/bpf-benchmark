"""Offline check: a context load keeps its displacement in the load instruction.

Regenerates B for the retained OTel requests with the tree's generator and reads
the BPF disassembly. Positive: tracepoint__sched_process_free and custom__generic
load context fields as `*(uN *)(rBASE + disp)`. Negative: no `rN += disp` feeds a
context load (the refused shape), and perf_unwind_php (no context-field load
through a restored base) still generates. Offline only; no verifier run."""
import json,os,re,subprocess,sys,tarfile,hashlib,glob
from pathlib import Path
ROOT=Path('/workspaces/repository');W=Path('/var/tmp/kprog-tmp/packet/ctxcheck');W.mkdir(parents=True,exist_ok=True)
tar=ROOT/'kprog/results/x86-verify-20261201/check-logs.tar.gz'
with tarfile.open(tar) as t: t.extractall(W/'arch',filter='data')
stage={hashlib.sha256(p.read_bytes()).hexdigest():p for p in (ROOT/'vendor/build/native-bpf/x86/stage/otelcol-ebpf-profiler').glob('*.o')}
env=dict(os.environ,KPROG_KERNEL_BTF='/workspaces/.agent-state/kprog-ck/build-x86/vmlinux',
 BPFREJIT_NATIVE_LOADER_SO=str(ROOT/'runner/build-llvmbpf/native_loader/libnative_loader.so'))
link=ROOT/'kprog/x86/native_lab/native_link/target/release/native-link'
want={'tracepoint__sched_process_free':'ctx','custom__generic':'ctx','perf_unwind_php':'none'}
results={}
for art in glob.glob(str(W/'arch/**/generated/artifacts.json'),recursive=True):
    a=json.load(open(art))
    if a.get('symbol') not in want or 'otelcol' not in str(a.get('native_object','')) and a['native_sha256'] not in stage: continue
    if a['native_sha256'] not in stage: continue
    d=Path(art).parents[1];out=W/('gen-'+a['symbol']);subprocess.run(['rm','-rf',str(out)])
    r=subprocess.run(['python3',str(ROOT/'kprog/trusted_service.py'),'generate-post','1',str(stage[a['native_sha256']]),a['symbol'],str(d/'metadata.json'),str(out/'generated'),str(link),str(W/'cache')],env=env,capture_output=True,text=True,stdin=subprocess.DEVNULL)
    assert r.returncode==0 and not json.loads(r.stdout.strip().splitlines()[-1])['error'],(a['symbol'],r.stderr[-300:])
    dis=subprocess.check_output(['llvm-objdump-18','-d','--no-show-raw-insn',str(out/'generated/trusted_x86.bpf.o')],text=True).splitlines()
    ins=[re.sub(r'^\s*\d+:\s*','',l) for l in dis if re.match(r'^\s*\d+:',l)]
    refused={'tracepoint__sched_process_free':('r1 += 0xc','r7 = *(u32 *)(r1 + 0x0)'),'custom__generic':('r1 += 0xa0','r1 = *(u64 *)(r1 + 0x0)'),'perf_unwind_php':None}[a['symbol']]
    bad=sum(1 for k in range(len(ins)-1) if refused and (ins[k],ins[k+1])==refused)
    ctxloads=sum(1 for l in ins if re.fullmatch(r'r\d+ = \*\(u\d+ \*\)\(r6 \+ 0x[0-9a-f]+\)',l) or re.fullmatch(r'r\d+ = \*\(u64 \*\)\(r2 \+ 0xa0\)',l))
    results[a['symbol']]=dict(copy_add_load_pairs=bad,direct_ctx_loads=ctxloads)
    assert bad==0,(a['symbol'],'context displacement still added before the load')
    if want[a['symbol']]=='ctx': assert ctxloads>0,a['symbol']
assert set(results)==set(want),results
print(json.dumps(results))
