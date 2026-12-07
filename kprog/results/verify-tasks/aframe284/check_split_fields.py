from pathlib import Path
import subprocess, sys, json
compiler, scratch, result = map(Path, sys.argv[1:])
scratch.mkdir(parents=True, exist_ok=True)
def run(args):
 return subprocess.run(list(map(str,args)),stdin=subprocess.DEVNULL,capture_output=True,text=True,check=True)
base = '''target datalayout = "e-p:64:64-i64:64-n8:16:32:64"
define internal i64 @f.native_region(ptr %p) noinline {
 %p8 = getelementptr i8, ptr %p, i64 8
 %a = load i64, ptr %p
 %b = load i64, ptr %p8
 %s = add i64 %a, %b
 store i64 %s, ptr %p8
 HELPER
 ret i64 %s
}
define i64 @f(i64 %x) {
 %p = alloca [16 x i8], align 8
 %p8 = getelementptr i8, ptr %p, i64 8
 store i64 %x, ptr %p
 store i64 19, ptr %p8
 EXTRA
 %r = call i64 @f.native_region(ptr %p)
 %v = load i64, ptr %p8
 %out = xor i64 %v, %r
 ret i64 %out
}
'''
cases = {
 'read_write': (base, True),
 'caller_read': (base.replace('EXTRA','%before = load i64, ptr %p8'), True),
 'mixed_join': (base.replace('EXTRA','%other = alloca [16 x i8], align 8\n store i64 7, ptr %other\n %c = icmp eq i64 %x, 0\n br i1 %c, label %left, label %right\nleft:\n br label %join\nright:\n br label %join\njoin:\n %selected = phi ptr [%p, %left], [%other, %right]\n %ignored = load i64, ptr %selected'), False),
 'overlap': (base.replace('EXTRA','store i32 7, ptr %p8'), False),
 'escape': (base.replace('EXTRA','%addr = ptrtoint ptr %p to i64'), False),
 'helper_escape': (base.replace('HELPER','%addr = ptrtoint ptr %p to i64'), False),
 'volatile': (base.replace('load i64, ptr %p8','load volatile i64, ptr %p8'), False),
 'partial_branch': (base.replace('EXTRA','%c = icmp eq i64 %x, 0\n br i1 %c, label %left, label %join\nleft:\n store i64 5, ptr %p8\n br label %join\njoin:'), True),
}
main=scratch/'main.c'
main.write_text('#include <stdio.h>\nextern unsigned long f(unsigned long);int main(void){unsigned long h=0;for(unsigned x=0;x<65536;x++)h=h*31+f(x);printf("%lu\\n",h);}\n')
results={}
for name,(text,expected) in cases.items():
 before=scratch/(name+'.ll');after=before.with_suffix('.bc')
 before.write_text(text.replace('EXTRA','').replace('HELPER',''))
 d=run([compiler,before,after,'--split-capture','0']).stderr
 assert 'split closed capture objects='+str(int(expected)) in d,(name,d)
 run(['opt-18','-passes=verify',after,'-disable-output'])
 sums=[]
 for opt in ['-O0','-O2']:
  for label,variant in [('before',before),('after',after)]:
   exe=scratch/(name+label+opt)
   run(['clang-18',opt,variant,main,'-o',exe]);sums.append(run([exe]).stdout.strip())
 assert len(set(sums))==1,(name,sums)
 results[name]=dict(split=expected,inputs=65536,checksums=sums)
result.write_text(json.dumps(results,indent=2)+'\n')
print('closed capture fields: 8 cases, 65536 inputs each, O0/O2 agree')
