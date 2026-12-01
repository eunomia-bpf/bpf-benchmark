"""Offline checks for the arena-difference rule.

Part 1, synthetic IR: a scalar minuend minus the arena base is laundered through
the private word; a pointer-derived minuend, another section, an external
arena, a non-64-bit or non-base subtrahend are left alone.
Part 2, real generated B: the retained OTel requests (check-logs.tar.gz) are
regenerated and their bounds input is run through the tool. perf_unwind_native,
perf_unwind_hotspot, perf_unwind_v8 and perf_unwind_dotnet (refused with
'math between map_value pointer and register with unbounded min value') launder
13, 18, 43 and 71 differences; perf_unwind_php (accepted) launders none.
No stock-verifier run."""
import json,os,re,subprocess,tarfile,hashlib,glob
from pathlib import Path
ROOT=Path('/workspaces/repository');W=Path('/var/tmp/kprog-tmp/packet/arenacheck');W.mkdir(parents=True,exist_ok=True)
TOOL=ROOT/'runner/build-llvmbpf/native_loader/packet-bounds'
ARENA='@arena = internal global [64 x i8] zeroinitializer, section ".bss.kprog_stack"'
cases={
 'scalar_load_minuend':dict(body=' %v = load volatile i64, ptr %slot\n %d = sub i64 %v, ptrtoint (ptr @arena to i64)',n=1),
 'scalar_minus_offset_base':dict(body=' %v = load volatile i64, ptr %slot\n %w = add i64 %v, -64\n %d = sub i64 %w, ptrtoint (ptr @arena to i64)',n=1),
 'phi_minuend':dict(body=' br i1 %c, label %a, label %b\na:\n %pa = ptrtoint ptr %slot to i64\n br label %j\nb:\n %pb = load volatile i64, ptr %slot\n br label %j\nj:\n %v = phi i64 [ %pa, %a ], [ %pb, %b ]\n %d = sub i64 %v, ptrtoint (ptr @arena to i64)',n=1),
 'pointer_minuend':dict(body=' %v = add i64 ptrtoint (ptr @arena to i64), 8\n %d = sub i64 %v, ptrtoint (ptr @arena to i64)',n=0),
 'other_section':dict(arena='@arena = internal global [64 x i8] zeroinitializer, section ".bss.user"',body=' %v = load volatile i64, ptr %slot\n %d = sub i64 %v, ptrtoint (ptr @arena to i64)',n=0),
 'external_arena':dict(arena='@arena = external global [64 x i8], section ".bss.kprog_stack"',body=' %v = load volatile i64, ptr %slot\n %d = sub i64 %v, ptrtoint (ptr @arena to i64)',n=0),
 'scalar_subtrahend':dict(body=' %v = load volatile i64, ptr %slot\n %d = sub i64 %v, 64',n=0),
 'arena_minuend':dict(body=' %v = load volatile i64, ptr %slot\n %d = sub i64 ptrtoint (ptr @arena to i64), %v',n=0),
 'i32_difference':dict(body=' %v = load volatile i32, ptr %slot\n %d = sub i32 %v, 4',n=0),
}
res={}
for name,c in cases.items():
 text=f"""target triple = "bpfel"
{c.get('arena',ARENA)}
define i64 @f(ptr %slot, i1 %c) {{
entry:
{c['body']}
 %r = zext i32 0 to i64
 ret i64 0
}}
"""
 if name=='i32_difference': text=text.replace('ret i64 0','ret i64 0')
 src=W/(name+'.ll');src.write_text(text);out=W/(name+'.bc')
 r=subprocess.run([str(TOOL),str(src),'-o',str(out)],capture_output=True,text=True,stdin=subprocess.DEVNULL);assert r.returncode==0,(name,r.stderr)
 n=int(re.search(r'arena differences laundered=(\d+)',r.stderr)[1]);assert n==c['n'],(name,n,r.stderr)
 dis=subprocess.check_output(['llvm-dis-18',str(out),'-o','-'],text=True)
 assert (('@kprog_launder_word' in dis and 'store volatile i64' in dis)==bool(c['n'])),name
 res[name]=n
tar=ROOT/'kprog/results/x86-verify-20261201/check-logs.tar.gz'
with tarfile.open(tar) as t: t.extractall(W/'arch',filter='data')
stage={hashlib.sha256(p.read_bytes()).hexdigest():p for p in (ROOT/'vendor/build/native-bpf/x86/stage/otelcol-ebpf-profiler').glob('*.o')}
env=dict(os.environ,KPROG_KERNEL_BTF='/workspaces/.agent-state/kprog-ck/build-x86/vmlinux',BPFREJIT_NATIVE_LOADER_SO=str(ROOT/'runner/build-llvmbpf/native_loader/libnative_loader.so'))
link=ROOT/'kprog/x86/native_lab/native_link/target/release/native-link'
want={'perf_unwind_native':13,'perf_unwind_hotspot':18,'perf_unwind_v8':43,'perf_unwind_dotnet':71,'perf_unwind_php':0}
real={}
for art in glob.glob(str(W/'arch/**/generated/artifacts.json'),recursive=True):
 a=json.load(open(art))
 if a.get('symbol') not in want or a.get('native_sha256') not in stage or a['symbol'] in real: continue
 out=W/('gen-'+a['symbol']);subprocess.run(['rm','-rf',str(out)])
 r=subprocess.run(['python3',str(ROOT/'kprog/trusted_service.py'),'generate-post','1',str(stage[a['native_sha256']]),a['symbol'],str(Path(art).parents[1]/'metadata.json'),str(out/'generated'),str(link),str(W/'cache')],env=env,capture_output=True,text=True,stdin=subprocess.DEVNULL)
 assert r.returncode==0 and not json.loads(r.stdout.strip().splitlines()[-1])['error'],(a['symbol'],r.stderr[-300:])
 cj=[json.loads(l) for l in open(out/'generated/commands.jsonl')]
 stderr=[j['stderr'] for j in cj if j['command'][0].endswith('packet-bounds')][0]
 real[a['symbol']]=int(re.search(r'arena differences laundered=(\d+)',stderr)[1])
assert real==want,(real,want)
print(json.dumps(dict(synthetic=res,real=real)))
