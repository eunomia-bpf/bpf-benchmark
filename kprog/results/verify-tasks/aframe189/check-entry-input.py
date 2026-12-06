from pathlib import Path
import subprocess,json,hashlib,re
root=Path('/var/tmp/kprog-worktrees/kprog-aframe189');raw=Path('/workspaces/kprog-raw/aframe189');scratch=Path('/var/tmp/kprog-tmp/aframe189')
parent=subprocess.check_output(['git','show','HEAD^:kprog/stock-path/include/stock_native_input.h'],cwd=root,text=True,stdin=subprocess.DEVNULL)
candidate=(root/'kprog/stock-path/include/stock_native_input.h').read_text()
body=r'''
#include <stdio.h>
#include <assert.h>
unsigned long long kprog_unspecified_input[1];
static unsigned calls;
static unsigned kind(unsigned long long x){calls++;kprog_unspecified_input[0]=x;return calls;}

int main(void){
_Static_assert(__builtin_types_compatible_p(__typeof__(NATIVE_LAB_ENTRY_INPUT(0)),unsigned long),"input type");

 for(unsigned i=0;i<257;i++)for(unsigned j=0;j<4;j++){
 unsigned long long v=(unsigned long long[]){0,~0ULL,1ULL<<63,0x123456789abcdefULL}[j]^i;
 calls=0;kprog_unspecified_input[0]=~v;
 unsigned long got=NATIVE_LAB_ENTRY_INPUT(kind(v));assert(calls==1&&got==(unsigned long)v);
 unsigned long second=NATIVE_LAB_ENTRY_INPUT((void)0);assert(second==got&&calls==1);
 printf("%u %u %lu %lu\n",i,j,got,second);
 }}
'''
results={}
for name,header in [('parent',parent),('candidate',candidate)]:
 source=scratch/(name+'-input.c');source.write_text('#define __bpf__ 1\n#define __TARGET_ARCH_arm64 1\n'+header+body);results[name]={}
 for opt in [0,2]:
  exe=scratch/(name+'-input'+str(opt));log=raw/(name+'-input'+str(opt)+'.log')
  with log.open('w') as f:subprocess.run(['clang-18',f'-O{opt}',str(source),'-o',str(exe)],stdin=subprocess.DEVNULL,stdout=f,stderr=f,check=True)
  output=subprocess.check_output([str(exe)],stdin=subprocess.DEVNULL)
  results[name]['O'+str(opt)]={'cases':len(output.splitlines()),'sha256':hashlib.sha256(output).hexdigest()}
 ir=scratch/(name+'-input.ll')
 subprocess.run(['clang-18','-O2','-Xclang','-disable-llvm-passes','-emit-llvm','-S',str(source),'-o',str(ir)],stdin=subprocess.DEVNULL,capture_output=True,check=True)
 text=ir.read_text();results[name]['frontend']={'allocations':len(re.findall(r' = alloca ',text)),'volatile_reads':len(re.findall(r'load volatile i64',text))}
assert len({v['O'+str(o)]['sha256'] for v in results.values() for o in [0,2]})==1
assert results['parent']['frontend']['volatile_reads']==results['candidate']['frontend']['volatile_reads']==2
(raw/'entry-input-unit.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results))
