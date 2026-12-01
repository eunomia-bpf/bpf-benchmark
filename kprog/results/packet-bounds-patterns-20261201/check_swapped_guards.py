"""Headlen guard written threshold-first: `threshold > span` lowers like `span < threshold`.

Cilium's `if (ctx_full_len(ctx) < ETH_HLEN)` style guards reach B as
`icmp ugt i32 %threshold, %head` where %head = len - data_len. The lowering
read operand 0 as the span and so dropped every compare with the span second.
Part 1: synthetic IR, both operand orders, positive and negative cases.
Part 2: B regenerated from the retained real requests (run 011952) for
cil_from_host, cil_from_netdev, cil_to_netdev; the counts before the rule were
1/1/1 and must now be 4/4/2. No verifier run."""
import json,os,re,subprocess,tarfile,hashlib,glob
from pathlib import Path
ROOT=Path('/workspaces/repository');W=Path('/var/tmp/kprog-tmp/pcfg/swapped');W.mkdir(parents=True,exist_ok=True)
TOOL=ROOT/'runner/build-llvmbpf/native_loader/packet-bounds'
def run(name,body):
 src=W/(name+'.ll');src.write_text(body);out=W/(name+'.bc')
 r=subprocess.run([str(TOOL),str(src),'-o',str(out)],stdin=subprocess.DEVNULL,capture_output=True,text=True)
 assert r.returncode==0,(name,r.stderr)
 n=int(re.search(r'packet length predicates lowered=(\d+)',r.stderr)[1])
 ir=subprocess.check_output(['llvm-dis-18',str(out),'-o','-'],stdin=subprocess.DEVNULL,text=True)
 return n,ir
def case(width=32,predicate='ugt',first='threshold',length=112,middle='',before='',context='%ctx',mask=255,section='tc'):
 b=f'''target triple = "bpfel"
declare ptr @bpf_cast_to_kern_ctx(ptr) section ".ksyms"
declare void @mutate(ptr)
define i1 @g(ptr %ctx, ptr %other, i{width} %unknown) section "{section}" {{
entry:
 {before}
 %kernel = call ptr @bpf_cast_to_kern_ctx(ptr {context})
 %length64 = call i64 asm sideeffect "$0 = *(u32 *)($1 + $2)", "=r,r,i,~{{memory}}"(ptr %kernel, i64 {length})
 %nonlinear64 = call i64 asm sideeffect "$0 = *(u32 *)($1 + $2)", "=r,r,i,~{{memory}}"(ptr %kernel, i64 116)
'''
 if width==32: b+=' %length = trunc i64 %length64 to i32\n %nonlinear = trunc i64 %nonlinear64 to i32\n %head = sub i32 %length, %nonlinear\n'
 else: b+=' %head = sub i64 %length64, %nonlinear64\n'
 b+=f' %threshold = and i{width} %unknown, {mask}\n {middle}\n'
 a,c=('%threshold','%head') if first=='threshold' else ('%head','%threshold')
 return b+f' %answer = icmp {predicate} i{width} {a}, {c}\n ret i1 %answer\n}}\n'
cases={
 'threshold_first_ugt':{},'threshold_first_ult':dict(predicate='ult'),'threshold_first_uge':dict(predicate='uge'),
 'threshold_first_ule':dict(predicate='ule'),'threshold_first_u64':dict(width=64),
 'span_first_ult':dict(first='head',predicate='ult'),
 'fresh_after_helper':dict(before='call void @mutate(ptr %ctx)'),
 'signed_threshold_first':dict(predicate='sgt',want=0),'signed_threshold_first_sle':dict(predicate='sle',want=0),
 'equality_threshold_first':dict(predicate='eq',want=0),
 'wrong_field':dict(length=108,want=0),'wrong_context':dict(context='%other',want=0),
 'xdp_section':dict(section='xdp',want=0),
}
got={}
for name,c in cases.items():
 want=c.pop('want',1)
 n,ir=run(name,case(**c));assert n==want,(name,n,want)
 assert ('%packet_bound = add i64' in ir)==bool(want),name
 if want: assert re.search(r'icmp (ugt|ult|uge|ule) i(32|64) %head, %threshold',ir) or re.search(r'icmp (ugt|ult|uge|ule) i(32|64) %threshold, %head',ir),name
 got[name]=n
# a guard whose mutation sits between the field reads and the compare is stale
n,_=run('stale',case(middle='call void @mutate(ptr %ctx)'))
assert n==0,n;got['stale_between_reads_and_compare']=n
# two non-span operands: nothing to lower
n,_=run('unrelated','target triple = "bpfel"\ndefine i1 @g(i32 %a, i32 %b, ptr %ctx) section "tc" {\n %c = icmp ugt i32 %a, %b\n ret i1 %c\n}\n')
assert n==0;got['unrelated_operands']=n
# real B
with tarfile.open(ROOT/'kprog/results/x86-verify-20261201/check-logs.tar.gz') as t: t.extractall(W/'arch',filter='data')
stage={hashlib.sha256(p.read_bytes()).hexdigest():p for p in (ROOT/'vendor/build/native-bpf/x86/stage/cilium').glob('*.o')}
env=dict(os.environ,KPROG_KERNEL_BTF='/workspaces/.agent-state/kprog-ck/build-x86/vmlinux',BPFREJIT_NATIVE_LOADER_SO=str(ROOT/'runner/build-llvmbpf/native_loader/libnative_loader.so'))
link=ROOT/'kprog/x86/native_lab/native_link/target/release/native-link'
want={'cil_from_host':4,'cil_from_netdev':4,'cil_to_netdev':2,'tail_ipv4_policy':1,'cil_host_policy':0,'tail_drop_notify':0}
real={}
for art in sorted(glob.glob(str(W/'arch/**/*_011952_*/**/generated/artifacts.json'),recursive=True)):
 a=json.load(open(art));s=a.get('symbol')
 if s not in want or s in real or a['native_sha256'] not in stage: continue
 out=W/('gen-'+s);subprocess.run(['rm','-rf',str(out)])
 r=subprocess.run(['python3',str(ROOT/'kprog/trusted_service.py'),'generate-post','1',str(stage[a['native_sha256']]),s,str(Path(art).parents[1]/'metadata.json'),str(out/'generated'),str(link),str(W/'cache')],env=env,capture_output=True,text=True,stdin=subprocess.DEVNULL)
 assert r.returncode==0 and not json.loads(r.stdout.strip().splitlines()[-1])['error'],(s,r.stderr[-300:])
 err=[json.loads(l)['stderr'] for l in open(out/'generated/commands.jsonl') if json.loads(l)['command'][0].endswith('packet-bounds')][0]
 real[s]=int(re.search(r'packet length predicates lowered=(\d+)',err)[1])
assert real==want,(real,want)
print(json.dumps(dict(synthetic=got,real=real)))
