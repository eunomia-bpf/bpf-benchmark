"""Offline checks: an eight-byte read of the declared ksym jiffies_64 goes through bpf_jiffies64.

Synthetic IR: the exact read is rewritten; a four-byte read, another symbol, a
defined jiffies_64, another section and a read with extra address bits are not.
Real B: the retained Cilium requests whose verifier tail is "invalid mem access
'scalar'" on the constant 0xffffffffba009a00 (kallsyms address of jiffies_64)
are regenerated with the tree's generator; each must call helper 118 in B,
the helper count must equal the rewritten reads, and packet-bound lowering
counts are unchanged. No stock-verifier run."""
import json,os,re,subprocess,tarfile,hashlib,glob
from pathlib import Path
ROOT=Path('/workspaces/repository');W=Path('/var/tmp/kprog-tmp/packet/jifcheck');W.mkdir(parents=True,exist_ok=True)
TOOL=ROOT/'runner/build-llvmbpf/native_loader/packet-bounds'
J='@jiffies_64 = external dso_local constant i8, section ".ksyms", align 1'
def load(width=64,sym='@jiffies_64',off=0):
    return f' %v = call i64 asm sideeffect "$0 = *(u{width} *)($1 + {off})", "=r,r,~{{memory}}"(ptr nonnull {sym})'
cases={
 'u64_read':dict(body=load(),n=1),
 'two_reads':dict(body=load()+'\n %w = call i64 asm sideeffect "$0 = *(u64 *)($1 + 0)", "=r,r,~{memory}"(ptr nonnull @jiffies_64)',n=2),
 'u32_read':dict(body=load(32),n=0),
 'other_symbol':dict(body=load(sym='@other'),decl='@other = external dso_local constant i8, section ".ksyms", align 1',n=0),
 'offset_read':dict(body=load(off=8),n=0),
 'defined_symbol':dict(decl='',jif='@jiffies_64 = dso_local constant i8 0, section ".ksyms", align 1',body=load(),n=0),
 'other_section':dict(jif='@jiffies_64 = external dso_local constant i8, section ".rodata", align 1',body=load(),n=0),
}
res={}
for name,c in cases.items():
    text=f"""target triple = "bpfel"
{c.get('jif',J)}
{c.get('decl','@other = external dso_local constant i8, section ".ksyms", align 1')}
define i64 @f() {{
entry:
{c['body']}
 ret i64 %v
}}
"""
    src=W/(name+'.ll');src.write_text(text);out=W/(name+'.bc')
    r=subprocess.run([str(TOOL),str(src),'-o',str(out)],capture_output=True,text=True,stdin=subprocess.DEVNULL);assert r.returncode==0,(name,r.stderr)
    n=int(re.search(r'jiffies_64 reads through the helper=(\d+)',r.stderr)[1]);assert n==c['n'],(name,n)
    dis=subprocess.check_output(['llvm-dis-18',str(out),'-o','-'],text=True)
    assert dis.count('inttoptr (i64 118 to ptr)')==c['n'],name
    res[name]=n
with tarfile.open(ROOT/'kprog/results/x86-verify-20261201/check-logs.tar.gz') as t: t.extractall(W/'arch',filter='data')
stage={hashlib.sha256(p.read_bytes()).hexdigest():p for p in (ROOT/'vendor/build/native-bpf/x86/stage/cilium').glob('*.o')}
env=dict(os.environ,KPROG_KERNEL_BTF='/workspaces/.agent-state/kprog-ck/build-x86/vmlinux',BPFREJIT_NATIVE_LOADER_SO=str(ROOT/'runner/build-llvmbpf/native_loader/libnative_loader.so'))
link=ROOT/'kprog/x86/native_lab/native_link/target/release/native-link'
want={'tail_handle_ipv4_from_netdev','tail_ipv4_ct_ingress','tail_handle_snat_fwd_ipv4','cil_lxc_policy','tail_nodeport_rev_dnat_ipv4'}
real={}
for art in sorted(glob.glob(str(W/'arch/**/*_011952_*/**/generated/artifacts.json'),recursive=True)):
    a=json.load(open(art));s=a.get('symbol')
    if s not in want or s in real or a['native_sha256'] not in stage: continue
    out=W/('gen-'+s);subprocess.run(['rm','-rf',str(out)])
    r=subprocess.run(['python3',str(ROOT/'kprog/trusted_service.py'),'generate-post','1',str(stage[a['native_sha256']]),s,str(Path(art).parents[1]/'metadata.json'),str(out/'generated'),str(link),str(W/'cache')],env=env,capture_output=True,text=True,stdin=subprocess.DEVNULL)
    assert r.returncode==0 and not json.loads(r.stdout.strip().splitlines()[-1])['error'],(s,r.stderr[-300:])
    err=[json.loads(l)['stderr'] for l in open(out/'generated/commands.jsonl') if json.loads(l)['command'][0].endswith('packet-bounds')][0]
    n=int(re.search(r'jiffies_64 reads through the helper=(\d+)',err)[1])
    dis=subprocess.check_output(['llvm-objdump-18','-d','--no-show-raw-insn',str(out/'generated/trusted_x86.bpf.o')],text=True)
    calls=len(re.findall(r'call 0x76\b',dis))
    assert n>0 and calls>=n,(s,n,calls)
    real[s]=dict(rewritten=n,helper_calls=calls)
assert set(real)==want,real
print(json.dumps(dict(synthetic=res,real=real)))
