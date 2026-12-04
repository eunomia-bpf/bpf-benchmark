from pathlib import Path
import subprocess,re,json
R=Path('/workspaces/kprog-raw/xregress8');S=Path('/var/tmp/kprog-tmp/xregress8/ir-check');S.mkdir(parents=True,exist_ok=True)
W=Path('/var/tmp/kprog-worktrees/kprog-xregress8')
tools={'before':'/workspaces/repository/runner/build-llvmbpf/native_loader/packet-bounds','fixed':str(W/'runner/build-llvmbpf/native_loader/packet-bounds')}
results=[]
for name,template,constraints,mask,write,expected in [
 ('byte-mask','$0 &= $2','=r,0,i',255,'',1),
 ('halfword-mask','$0 &= $2','=r,0,i',65535,'',1),
 ('memory-clobber','$0 &= $2','=r,0,i,~{memory}',255,'',0),
 ('different-operation','$0 |= $2','=r,0,i',255,'',0),
 ('skb-write','$0 &= $2','=r,0,i',255,'store i32 0, ptr %lp',0)]:
 ir='''target triple = "bpf"
declare ptr @bpf_cast_to_kern_ctx(ptr) section ".ksyms"
define i64 @entry(ptr %ctx) section "classifier" {
 %skb = call ptr @bpf_cast_to_kern_ctx(ptr %ctx)
 %lp = getelementptr i8, ptr %skb, i64 112
 %len = load i32, ptr %lp
 %dp = getelementptr i8, ptr %skb, i64 116
 %nonlinear = load i32, ptr %dp
 %span = sub i32 %len, %nonlinear
 %mask = call i64 asm sideeffect "TEMPLATE", "CONSTRAINTS"(i64 14, i64 MASK)
 WRITE
 %threshold = trunc i64 %mask to i32
 %cmp = icmp ult i32 %span, %threshold
 %result = zext i1 %cmp to i64
 ret i64 %result
}
'''.replace('TEMPLATE',template).replace('CONSTRAINTS',constraints).replace('MASK',str(mask)).replace('WRITE',write)
 src=R/(name+'.ll');src.write_text(ir);bc=S/(name+'.bc')
 subprocess.run(['llvm-as-18',str(src),'-o',str(bc)],check=True,stdin=subprocess.DEVNULL)
 for version,tool in tools.items():
  p=subprocess.run([tool,str(bc),'-o',str(S/(name+'-'+version+'.bc'))],capture_output=True,text=True,stdin=subprocess.DEVNULL,check=True)
  count=int(re.search(r'packet length predicates lowered=(\d+)',p.stderr)[1]);want=expected if version=='fixed' else 0
  results.append(dict(case=name,version=version,lowered=count,expected=want,diagnostic=p.stderr))
  assert count==want,(name,version,count,want,p.stderr)
(R/'ir-checks.json').write_text(json.dumps(results,indent=2));print('passed',len(results),'packet-guard cases')
