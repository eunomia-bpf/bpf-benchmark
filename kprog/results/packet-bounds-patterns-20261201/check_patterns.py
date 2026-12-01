"""Offline ARM packet-range pattern regressions; no program is executed."""
import sys, json, hashlib, subprocess
from pathlib import Path
from collections import OrderedDict
from dataclasses import replace
ROOT=Path('/workspaces/repository')
sys.path.insert(0,str(ROOT/'kprog/arm64/micro-prog'))
import generate_micro_sim_proofs as g
HERE=Path(__file__).resolve().parent
RAW=Path('/workspaces/kprog-raw/perf/packet-bounds-patterns-20261201')
RAW.mkdir(parents=True,exist_ok=True)
def disassemble(obj,symbol):
 return g.parse_flat_instructions(subprocess.check_output(
  ['aarch64-linux-gnu-objdump','-dr','--disassemble='+symbol,str(obj)],text=True))
def ins(addr,op,*args):return g.NativeInsn(addr,op,tuple(args),op+' '+', '.join(args))
native=ROOT/'vendor/build/native-bpf/arm64/stage/cilium'
body=disassemble(native/'bpf_lxc.native.o','cil_from_container')
pair=next(i for i in body if i.mnemonic=='ldp' and i.operands==('w8','w9','[x0, #112]'))
at={i.addr:i for i in body}
branch=at[pair.addr+12];target=g.branch_target(branch.operands[0])
fixture=[next(i for i in body if i.mnemonic=='mov' and i.operands==('x19','x0')),
 *[at[pair.addr+j] for j in [0,4,8,12]],
 ins(branch.addr+4,'mov','w0','#0'),ins(branch.addr+8,'ret'),
 at[target],at[target+4],ins(target+8,'mov','w0','w24'),ins(target+12,'ret')]
match=g.entry_skb_headlen_branch
expected=(branch.addr,14,True,target,'ARM64_X8')
assert match(fixture,set())==expected
checks={'actual_cilium_saved_context_alias':True}
def no(name,body,incoming=set()):
 assert match(body,incoming) is None,name
 checks[name]=True
alias=fixture[0]
no('unknown_alias',[replace(alias,operands=('x19','x1')),*fixture[1:]])
no('narrow_alias',[replace(alias,operands=('w19','w0')),*fixture[1:]])
no('overwritten_alias',[alias,ins(alias.addr+4,'mov','x19','x1'),*fixture[1:]])
no('narrow_overwrite',[alias,ins(alias.addr+4,'mov','w19','w1'),*fixture[1:]])
no('alias_writeback',[alias,ins(alias.addr+4,'ldr','x8','[x19]','#8'),*fixture[1:]])
no('alternate_alias_entry',fixture,{alias.addr})
no('alternate_pair_entry',fixture,{pair.addr})
no('helper_before_guard',[alias,ins(alias.addr+4,'bl','0x9990'),*fixture[1:]])
no('external_write',[alias,ins(alias.addr+4,'str','w1','[x19, #48]'),*fixture[1:]])
no('wrong_data_field',[replace(i,operands=('x8','[x19, #216]')) if i.addr==target else i for i in fixture])
no('wrong_headlen_field',[replace(i,operands=('w8','w9','[x0, #116]')) if i.addr==pair.addr else i for i in fixture])
text=g.render_program('saved_ctx','entry',OrderedDict(entry=fixture),'tc')
assert 'Existing native headlen guard' in text
assert '__a64_guard_data + 14ULL > __a64_guard_end' in text
assert 'WRITE_REG_PTR_TAG(ARM64_X8' in text
checks['rendered_bound_uses_accessed_pointer']=True
text=text.replace('#include "../arm64_sim_local_bpf.h"','#include "'+str(ROOT/'kprog/arm64/arm64_sim_local_bpf.h')+'"')
scratch=Path('/var/tmp/kprog-tmp/perf/packet-bounds-patterns-20261201')
scratch.mkdir(parents=True,exist_ok=True)
source=scratch/'saved-context.bpf.c';source.write_text(text)
cmd=['clang-18','-w','-g','-O2','-target','bpf','-D__TARGET_ARCH_arm64',
 '-I'+str(ROOT/'vendor/libbpf/include/uapi'),'-I'+str(ROOT/'vendor/libbpf/src'),
 '--sysroot='+str(ROOT/'.cache/qemu-arm64-root'),'-I'+str(ROOT/'.cache/qemu-arm64-root/usr/include/aarch64-linux-gnu'),
 '-c',str(source),'-o',str(scratch/'saved-context.bpf.o')]
r=subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
(RAW/'alias-compile.log').write_text(r.stdout);assert r.returncode==0,r.stdout
listing=subprocess.check_output(['llvm-objdump-18','-dr',str(scratch/'saved-context.bpf.o')],text=True)
(RAW/'alias-bpf.disassembly').write_text(listing)
assert '+ 80)' in listing or '+ 0x50)' in listing,listing
checks['offline_bpf_contains_public_data_end_read']=True
manifest=json.loads((native/'manifest.json').read_text())
corpus=[]
for obj,symbol in sorted({(r['native_object'],r['symbol']) for r in manifest['objects'] if 'symbol' in r}):
 body=disassemble(native/obj,symbol)
 incoming={g.branch_target(i.operands[-1]) for i in body if
  i.mnemonic in {'b','bl','cbz','cbnz','tbz','tbnz'} or i.mnemonic.startswith('b.')}
 incoming|={g.branch_target(i.operands[1]) for i in body if i.mnemonic=='adr'}
 found=match(body,incoming)
 corpus.append(dict(object=obj,symbol=symbol,sha256=hashlib.sha256((native/obj).read_bytes()).hexdigest(),match=found))
result=dict(checks=checks,matched=[r for r in corpus if r['match']],explicit_entries=len(corpus),
 corpus=corpus,source_sha256=hashlib.sha256((ROOT/'kprog/arm64/micro-prog/generate_micro_sim_proofs.py').read_bytes()).hexdigest(),
 scope='Actual producer slice and offline generation/compilation only; no B load, ARM guest or x86 target execution. Full historical request/verifier acceptance remains pending.')
(HERE/'alias-checks.json').write_text(json.dumps(result,indent=2)+'\n')
(RAW/'alias-checks.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(dict(checks=len(checks),matched=len(result['matched']),entries=len(corpus))))
