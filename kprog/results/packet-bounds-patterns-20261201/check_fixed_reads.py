"""Offline IR regressions: headlen guards read through the fixed-displacement template.

The full Cilium entries read len/data_len as `$0 = *(u32 *)($1 + 0)` on an
address formed as inttoptr(ptrtoint(ctx) + disp). The headlen recognizer and
its freshness walk accept that template as the existing `$1 + $2` one."""
from pathlib import Path
import subprocess,json,hashlib
ROOT=Path('/workspaces/repository');HERE=Path(__file__).resolve().parent
TMP=Path('/var/tmp/kprog-tmp/perf/packet-bounds-patterns-20261201/fixed');TMP.mkdir(parents=True,exist_ok=True)
TOOL=ROOT/'runner/build-llvmbpf/native_loader/packet-bounds'
def fixed(name,base,disp,width=32):
 return (f' %{name}a = ptrtoint ptr {base} to i64\n %{name}b = add i64 %{name}a, {disp}\n %{name}p = inttoptr i64 %{name}b to ptr\n'
  f' %{name}64 = call i64 asm sideeffect "$0 = *(u{width} *)($1 + 0)", "=r,r,~{{memory}}"(ptr %{name}p)\n')
cases={
 'fixed_reads':{},
 'fixed_other_read_between':dict(between=fixed('x','%ctx',40)),
 'fixed_cb_store_between':dict(between=' %cb = call i64 asm sideeffect "$0 = $2'+chr(92)+'0A*(u8 *)($1 + $3) = $0", "=&r,r,r,i,~{memory}"(ptr %ctx, i64 0, i64 48)'),
 'wrong_length_offset':dict(length=108,expected=0),
 'wrong_nonlinear_offset':dict(nonlinear=120,expected=0),
 'wrong_context':dict(base='%kother',expected=0),
 'wrong_width':dict(width=16,expected=0),
 'helper_between':dict(between=' call void @mutate(ptr %ctx)',expected=0),
 'fixed_store_between':dict(between=' call void asm sideeffect "*(u32 *)($0 + 0) = 0", "r,~{memory}"(ptr %ctx)',expected=0),
}
results={}
for name,c in cases.items():
 base=c.get('base','%kernel');width=c.get('width',32)
 text=f"""target triple = "bpfel"
declare void @mutate(ptr)
declare ptr @bpf_cast_to_kern_ctx(ptr) section ".ksyms"
define i64 @f(ptr %ctx, ptr %other) section "classifier" {{
entry:
 %kernel = call ptr @bpf_cast_to_kern_ctx(ptr %ctx)
 %kother = call ptr @bpf_cast_to_kern_ctx(ptr %other)
{fixed('len',base,c.get('length',112),width)} %length = trunc i64 %len64 to i32
{fixed('dl',base,c.get('nonlinear',116),width)} %nonlinear = trunc i64 %dl64 to i32
{c.get('between','')}
 %headlen = sub i32 %length, %nonlinear
 %small = icmp ult i32 %headlen, 34
 br i1 %small, label %drop, label %ok
ok:
 %data = call i64 asm sideeffect "$0 = *(u32 *)($1 + $2)", "=r,r,i,~{{memory}}"(ptr %ctx, i64 76)
 %ptr = inttoptr i64 %data to ptr
 %v = load i16, ptr %ptr, align 1
 %r = zext i16 %v to i64
 ret i64 %r
drop:
 ret i64 0
}}
"""
 src=TMP/(name+'.ll');src.write_text(text)
 run=subprocess.run([str(TOOL),str(src),'-o',str(TMP/(name+'.bc'))],stdin=subprocess.DEVNULL,capture_output=True,text=True)
 assert run.returncode==0,(name,run.stderr)
 expected=c.get('expected',1)
 line=[l for l in run.stderr.splitlines() if l.startswith('packet length predicates lowered=')][0]
 assert line=='packet length predicates lowered=%d'%expected,(name,run.stderr)
 results[name]=dict(expected=expected,source_sha256=hashlib.sha256(text.encode()).hexdigest())
report=dict(cases=results,tool_sha256=hashlib.sha256(TOOL.read_bytes()).hexdigest(),
 scope='%d offline IR cases (%d positive); host compiler only, no B load.'%(len(results),sum(v['expected'] for v in results.values())))
(HERE/'fixed-read-checks.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(dict(cases=len(results),positive=sum(v['expected'] for v in results.values()))))
