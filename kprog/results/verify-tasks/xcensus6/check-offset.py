from pathlib import Path
import subprocess,re
root=Path('/var/tmp/kprog-worktrees/kprog-xcensus6')
r=Path('/workspaces/kprog-raw/xcensus6')
functions=[]
for name,base,constraints in [('same','arena','=r,r,0'),('different','other','=r,r,0'),('different_template','arena','=r,0,r')]:
 functions.append('''define i64 @NAME(i64 %offset, i64 %induction) {
 %address = call ptr asm sideeffect "$0 += $1", "CONSTRAINTS"(i64 %offset, ptr inttoptr (i64 add (i64 ptrtoint (ptr @arena to i64), i64 376) to ptr))
 %bits = ptrtoint ptr %address to i64
 %sum = add i64 %induction, %bits
 %delta = sub i64 %sum, add (i64 ptrtoint (ptr @BASE to i64), i64 376)
 ret i64 %delta
}'''.replace('NAME',name).replace('BASE',base).replace('CONSTRAINTS',constraints))
(r/'offset-cases.ll').write_text('target triple = "bpf"\n@arena = global [376 x i8] zeroinitializer\n@other = global [376 x i8] zeroinitializer\n'+'\n'.join(functions)+'\n')
subprocess.run([str(root/'runner/build-llvmbpf/native_loader/packet-bounds'),str(r/'offset-cases.ll'),'-o',str(r/'offset-cases.bc')],check=True,capture_output=True)
subprocess.run(['llvm-dis-18',str(r/'offset-cases.bc'),'-o',str(r/'offset-cases.out.ll')],check=True)
subprocess.run(['opt-18','-passes=verify','-disable-output',str(r/'offset-cases.bc')],check=True)
s=(r/'offset-cases.out.ll').read_text()
for name in ['same','different','different_template']:
 body=re.search(r'define i64 @'+name+r'\([^}]+\}',s).group()
 if name=='same':
  assert '$0 -= $2' not in body,body
  assert re.search(r'add i64 %offset, %induction',body),body
 else: assert '$0 -= $2' in body,body
 print(name+': passed')
(r/'offset-check.txt').write_text('same: passed\ndifferent: passed\ndifferent_template: passed\nLLVM module verification: passed\n')
