"""Inspect the actual native guard's wide-register headlen normal form."""
from pathlib import Path
from collections import OrderedDict
import subprocess,sys,json
ROOT=Path('/workspaces/repository')
sys.path.insert(0,str(ROOT/'kprog/arm64/micro-prog'))
import generate_micro_sim_proofs as g
TMP=Path('/var/tmp/kprog-tmp/perf/packet-bounds-patterns-20261201/registers')
TMP.mkdir(parents=True,exist_ok=True)
RAW=Path('/workspaces/kprog-raw/perf/packet-bounds-patterns-20261201')
native=ROOT/'vendor/build/native-bpf/arm64/stage/cilium/bpf_lxc.native.o'
listing=subprocess.check_output(['aarch64-linux-gnu-objdump','-dr','--disassemble=cil_from_container',str(native)],text=True)
body=g.parse_flat_instructions(listing);at={i.addr:i for i in body}
pair=next(i for i in body if i.mnemonic=='ldp' and i.operands==('w8','w9','[x0, #112]'))
branch=at[pair.addr+12];target=g.branch_target(branch.operands[0])
def ins(a,op,*args):return g.NativeInsn(a,op,tuple(args),op+' '+', '.join(args))
fixture=[next(i for i in body if i.mnemonic=='mov' and i.operands==('x19','x0')),
 *[at[pair.addr+j] for j in [0,4,8,12]],ins(branch.addr+4,'mov','w0','#0'),ins(branch.addr+8,'ret'),
 at[target],at[target+4],ins(target+8,'mov','w0','w24'),ins(target+12,'ret')]
# Observe the pre-fix software condition. This affects this render only.
g.entry_skb_headlen_branch=lambda *args:None
text=g.render_program('register_headlen','entry',OrderedDict(entry=fixture),'tc')
text=text.replace('#include "../arm64_sim_local_bpf.h"','#include "'+str(ROOT/'kprog/arm64/arm64_sim_local_bpf.h')+'"')
source=TMP/'legacy.bpf.c';source.write_text(text)
bc=TMP/'legacy.bc'
cmd=['clang-18','-w','-g','-O2','-target','bpf','-D__TARGET_ARCH_arm64',
 '-I'+str(ROOT/'vendor/libbpf/include/uapi'),'-I'+str(ROOT/'vendor/libbpf/src'),
 '--sysroot='+str(ROOT/'.cache/qemu-arm64-root'),'-I'+str(ROOT/'.cache/qemu-arm64-root/usr/include/aarch64-linux-gnu'),
 '-emit-llvm','-c',str(source),'-o',str(bc)]
subprocess.run(cmd,stdin=subprocess.DEVNULL,check=True)
ir=subprocess.check_output(['llvm-dis-18',str(bc),'-o','-'],text=True)
(RAW/'register-legacy.ll').write_text(ir)
(RAW/'register-native.disassembly').write_text(listing)
print('actual native software condition: wide subtraction, u32 bit mask and unsigned comparison')

# The baseline observes the missing rule; normal mode requires its correction.
import hashlib,re
tool=ROOT/'runner/build-llvmbpf/native_loader/packet-bounds'
result=TMP/'normalized.bc'
run=subprocess.run([str(tool),str(bc),'-o',str(result)],stdin=subprocess.DEVNULL,capture_output=True,text=True)
assert run.returncode==0,run.stderr
count=int(re.search(r'packet length predicates lowered=(\d+)',run.stderr)[1])
expected=0 if '--before-fix' in sys.argv else 1
assert count==expected,run.stderr
lowered=subprocess.check_output(['llvm-dis-18',str(result),'-o','-'],text=True)
(RAW/('register-span-before.ll' if expected==0 else 'register-span-after.ll')).write_text(lowered)
report=dict(lowered=count,expected=expected,native_object_sha256=hashlib.sha256(native.read_bytes()).hexdigest(),
 native_disassembly_sha256=hashlib.sha256(listing.encode()).hexdigest(),input_ir_sha256=hashlib.sha256(bc.read_bytes()).hexdigest(),
 normalized_ir_sha256=hashlib.sha256(result.read_bytes()).hexdigest(),tool_sha256=hashlib.sha256(tool.read_bytes()).hexdigest(),
 diagnostic=run.stderr,scope='Actual cil_from_container headlen slice, ARM generator software-flags path without the entry fast recognizer. Offline BPF-target IR only, no B load or target execution.')
destination=(RAW/'register-span-before.json') if expected==0 else Path(__file__).with_name('register-span-checks.json')

print(json.dumps(dict(packet_predicates_lowered=count,expected=expected)))

if expected:
 cases={
  'wide_u32_mask':{},'wide_unmasked':dict(mask=None),
  'fresh_after_helper':dict(before='call void @mutate(ptr %ctx)'),
  'sparse_bit_mask':dict(mask=0xff00ff00),'commuted_mask':dict(commute=True),
  'uge_guard':dict(predicate='uge',size=14),'ult_guard':dict(predicate='ult',size=14),
  'ule_guard':dict(predicate='ule',size=13),'u32_register':dict(width=32),
  'unknown_mask':dict(dynamic=True,want=0),
  'signed_masked_guard':dict(predicate='sgt',want=0),
  'stale_guard':dict(middle='call void @mutate(ptr %ctx)',want=0),
  'wrong_length':dict(length=108,want=0),
  'wrong_data_len':dict(nonlinear=120,want=0),
  'wide_kernel_load':dict(load='u64',want=0),
  'reversed_subtract':dict(reverse=True,want=0),
  'raw_context':dict(section='raw_tracepoint',want=0),
  'xdp_context':dict(section='xdp',want=0),
 }
 records={}
 for name,c in cases.items():
  width=c.get('width',64);mask=c.get('mask',4294967294)
  value='%head'
  body=f"""
target triple = "bpfel"
declare ptr @bpf_cast_to_kern_ctx(ptr) section ".ksyms"
declare void @mutate(ptr)
define i1 @register_guard(ptr %ctx, i64 %unknown) section "{c.get('section','tc')}" {{
entry:
 {c.get('before','')}
 %kernel = call ptr @bpf_cast_to_kern_ctx(ptr %ctx)
 %length64 = call i64 asm sideeffect "$0 = *({c.get('load','u32')} *)($1 + $2)", "=r,r,i,~{{memory}}"(ptr %kernel, i64 {c.get('length',112)})
 %nonlinear64 = call i64 asm sideeffect "$0 = *(u32 *)($1 + $2)", "=r,r,i,~{{memory}}"(ptr %kernel, i64 {c.get('nonlinear',116)})
"""
  left,right='%length64','%nonlinear64'
  if width==32:
   body+=' %length = trunc i64 %length64 to i32\n %nonlinear = trunc i64 %nonlinear64 to i32\n'
   left,right='%length','%nonlinear'
  if c.get('reverse'):left,right=right,left
  body+=f' %head = sub i{width} {left}, {right}\n'
  if mask is not None:
   constant='%unknown' if c.get('dynamic') else str(mask)
   args=constant+', %head' if c.get('commute') else '%head, '+constant
   body+=f' %masked = and i{width} {args}\n';value='%masked'
  body+=f" {c.get('middle','')}\n %answer = icmp {c.get('predicate','ugt')} i{width} {value}, {c.get('size',13)}\n ret i1 %answer\n}}\n"
  source=TMP/(name+'.ll');source.write_text(body);out=TMP/(name+'.bc')
  result_run=subprocess.run([str(tool),str(source),'-o',str(out)],stdin=subprocess.DEVNULL,capture_output=True,text=True)
  assert result_run.returncode==0,(name,result_run.stderr)
  lowered_count=int(re.search(r'packet length predicates lowered=(\d+)',result_run.stderr)[1])
  assert lowered_count==c.get('want',1),(name,result_run.stderr)
  output=subprocess.check_output(['llvm-dis-18',str(out),'-o','-'],text=True)
  if lowered_count and mask is not None:assert '%masked = and ' in output,name
  records[name]=dict(expected=c.get('want',1),lowered=lowered_count,input_sha256=hashlib.sha256(body.encode()).hexdigest(),
   output_sha256=hashlib.sha256(out.read_bytes()).hexdigest())
  (RAW/('mask-'+name+'.ll')).write_text(body)
  (RAW/('mask-'+name+'.lowered.ll')).write_text(output)
 # A masked unsigned accepted lower bound always implies the unmasked bound;
 # this is the fact exposed, while the exact original predicate is retained.
 for h in [0,1,13,14,15,16,65535,2**31,2**32-1]:
  for mask in [0,0xfffffffe,0xfffffff0,0xff00ff00,0xffffffff]:
   for size in [0,1,13,14,65535,2**32-1]:
    if (h&mask)>=size:assert h>=size
    if (h&mask)>size:assert h>size
 report['synthetic_cases']=records
 report['unsigned_mask_lower_bound_implication']=True
 print(json.dumps(dict(synthetic=len(records),positive=sum(c['lowered'] for c in records.values()))))
destination.write_text(json.dumps(report,indent=2)+'\n')
