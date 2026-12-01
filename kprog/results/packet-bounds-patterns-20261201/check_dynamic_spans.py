"""Offline regression for Cilium's byte-valued Ethernet header threshold."""
from pathlib import Path
from collections import OrderedDict
import hashlib,json,re,subprocess,sys
ROOT=Path('/workspaces/repository');HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'kprog/arm64/micro-prog'))
import generate_micro_sim_proofs as g
TMP=Path('/var/tmp/kprog-tmp/perf/packet-bounds-patterns-20261201/dynamic');TMP.mkdir(parents=True,exist_ok=True)
RAW=Path('/workspaces/kprog-raw/perf/packet-bounds-patterns-20261201')
TOOL=ROOT/'runner/build-llvmbpf/native_loader/packet-bounds'
native=ROOT/'vendor/build/native-bpf/arm64/stage/cilium/bpf_host.native.o'
listing=subprocess.check_output(['aarch64-linux-gnu-objdump','-dr','--disassemble=cil_to_netdev',str(native)],text=True,stdin=subprocess.DEVNULL)
body=g.parse_flat_instructions(listing)
fixture=[i for i in body if 0xc9bc<=i.addr<=0xc9fc]
fixture += [g.NativeInsn(0xca00,'mov',('w0','w28'),'mov w0, w28'),g.NativeInsn(0xca04,'ret',(),'ret')]
assert len(fixture)==19
binding=dict(native_symbol='__config_eth_header_length',proof_symbol='config_header_length',kind=2,value_offset=0,source_insn=0)
text=g.render_program('dynamic_headlen','entry',OrderedDict(entry=fixture),'tc',source_map_bindings=[binding])
text=text.replace('#include "../arm64_sim_local_bpf.h"','#include "'+str(ROOT/'kprog/arm64/arm64_sim_local_bpf.h')+'"')
source=TMP/'native.bpf.c';source.write_text(text);bc=TMP/'native.bc'
subprocess.run(['clang-18','-w','-g','-O2','-target','bpf','-D__TARGET_ARCH_arm64',
 '-I'+str(ROOT/'vendor/libbpf/include/uapi'),'-I'+str(ROOT/'vendor/libbpf/src'),
 '--sysroot='+str(ROOT/'.cache/qemu-arm64-root'),'-I'+str(ROOT/'.cache/qemu-arm64-root/usr/include/aarch64-linux-gnu'),
 '-emit-llvm','-c',str(source),'-o',str(bc)],stdin=subprocess.DEVNULL,check=True)
ir=subprocess.check_output(['llvm-dis-18',str(bc),'-o','-'],text=True,stdin=subprocess.DEVNULL)
(RAW/'dynamic-native.disassembly').write_text(listing);(RAW/'dynamic-input.ll').write_text(ir)
run=subprocess.run([str(TOOL),str(bc),'-o',str(TMP/'native.after.bc')],stdin=subprocess.DEVNULL,capture_output=True,text=True)
assert run.returncode==0,run.stderr
count=int(re.search(r'packet length predicates lowered=(\d+)',run.stderr)[1])
expected=0 if '--before-fix' in sys.argv else 1
assert count==expected,run.stderr
report=dict(actual_lowered=count,expected=expected,native_sha256=hashlib.sha256(native.read_bytes()).hexdigest(),input_sha256=hashlib.sha256(bc.read_bytes()).hexdigest(),tool_sha256=hashlib.sha256(TOOL.read_bytes()).hexdigest(),diagnostic=run.stderr,
 scope='Actual cil_to_netdev prefix with external byte-valued config binding and diagnostic direct return. Offline generation only; no B load or target execution.')
(HERE/('dynamic-span-before.json' if expected==0 else 'dynamic-span-checks.json')).write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(dict(actual_lowered=count,expected=expected)))
if expected:
 obj=TMP/'native.bpf.o'
 subprocess.run(['llc-18','-march=bpf','-mcpu=v3','-filetype=obj',str(TMP/'native.after.bc'),'-o',str(obj)],stdin=subprocess.DEVNULL,check=True)
 assembly=subprocess.check_output(['llvm-objdump-18','-d',str(obj)],stdin=subprocess.DEVNULL,text=True)
 assert re.search(r'\*\(u32 \*\)\(r\d+ \+ 0x50\)',assembly)
 assert re.search(r'if r\d+ > r\d+ goto',assembly)
 (RAW/'dynamic-bpf.disassembly').write_text(assembly)
 report['bpf_object_sha256']=hashlib.sha256(obj.read_bytes()).hexdigest()
 report['bpf_disassembly_sha256']=hashlib.sha256(assembly.encode()).hexdigest()
 cases={
  'byte_threshold':{},'u32_byte_threshold':dict(width=32),
  'strict_above':dict(predicate='ugt'),'reject_below':dict(predicate='ult'),
  'reject_at_or_below':dict(predicate='ule'),'u16_maximum':dict(mask=65535),
  'strict_at_maximum':dict(mask=65535,predicate='ugt',masked=True),
  'too_large':dict(mask=131071,masked=True),'unbounded':dict(mask=None,masked=True),'unbounded_strict':dict(mask=None,predicate='ult',masked=True),
  'signed_threshold':dict(predicate='sge',want=0),'equal_threshold':dict(predicate='eq',want=0),
  'stale_fields':dict(middle='call void @mutate(ptr %ctx)',want=0),
  'fresh_fields':dict(before='call void @mutate(ptr %ctx)'),
  'wrong_field':dict(length=108,want=0),'wrong_context':dict(context='%other',want=0),
  'xdp_section':dict(section='xdp',want=0),'raw_section':dict(section='raw_tracepoint',want=0),
  'private_choice':dict(middle='%choice = call i64 asm sideeffect ".8byte ${1:c}", "={r0},i"(i64 8590364855)'),
  'wrong_choice_kind':dict(middle='%choice = call i64 asm sideeffect ".8byte ${1:c}", "={r0},i"(i64 8590299319)',want=0),
  'wrong_choice_abi':dict(middle='%choice = call i64 asm sideeffect ".8byte ${1:c}", "={r0},i"(i64 4295397559)',want=0),
  'wrong_choice_register':dict(middle='%choice = call i64 asm sideeffect ".8byte ${1:c}", "={r1},i"(i64 8590364855)',want=0),
 }
 records={}
 for name,c in cases.items():
  width=c.get('width',64);mask=c.get('mask',255)
  body=f'''target triple = "bpfel"
declare ptr @bpf_cast_to_kern_ctx(ptr) section ".ksyms"
declare void @mutate(ptr)
define i1 @dynamic_guard(ptr %ctx, ptr %other, i{width} %unknown) section "{c.get('section','tc')}" {{
entry:
 {c.get('before','')}
 %kernel = call ptr @bpf_cast_to_kern_ctx(ptr {c.get('context','%ctx')})
 %length64 = call i64 asm sideeffect "$0 = *(u32 *)($1 + $2)", "=r,r,i,~{{memory}}"(ptr %kernel, i64 {c.get('length',112)})
 %nonlinear64 = call i64 asm sideeffect "$0 = *(u32 *)($1 + $2)", "=r,r,i,~{{memory}}"(ptr %kernel, i64 116)
'''
  if width==32:
   body+=' %length = trunc i64 %length64 to i32\n %nonlinear = trunc i64 %nonlinear64 to i32\n %head = sub i32 %length, %nonlinear\n'
  else:body+=' %head = sub i64 %length64, %nonlinear64\n'
  if mask is not None:body+=f' %threshold = and i{width} %unknown, {mask}\n'
  value='%threshold' if mask is not None else '%unknown'
  body+=f" {c.get('middle','')}\n %answer = icmp {c.get('predicate','uge')} i{width} %head, {value}\n ret i1 %answer\n}}\n"
  source=TMP/(name+'.ll');source.write_text(body);out=TMP/(name+'.bc')
  result=subprocess.run([str(TOOL),str(source),'-o',str(out)],stdin=subprocess.DEVNULL,capture_output=True,text=True)
  assert result.returncode==0,(name,result.stderr)
  count=int(re.search(r'packet length predicates lowered=(\d+)',result.stderr)[1]);want=c.get('want',1)
  assert count==want,(name,result.stderr)
  lowered=subprocess.check_output(['llvm-dis-18',str(out),'-o','-'],stdin=subprocess.DEVNULL,text=True)
  assert ('%packet_bound = add i64' in lowered)==bool(want),name
  if want:
   assert f'icmp {c.get("predicate","uge")} i{width} %head, {value}' in lowered,name
   masked=c.get('masked',False)
   assert ('%packet_extent = and i64' in lowered)==masked,name
   if c.get('predicate') in {'ugt','ule'}:assert ('add i64 %packet_extent, 1' if masked else 'add i64 %threshold, 1') in lowered,name
  records[name]=dict(lowered=count,expected=want,input_sha256=hashlib.sha256(body.encode()).hexdigest(),output_sha256=hashlib.sha256(out.read_bytes()).hexdigest())
  (RAW/('dynamic-'+name+'.input.ll')).write_text(body);(RAW/('dynamic-'+name+'.lowered.ll')).write_text(lowered)
 # On every accepting native path, its bit-cleared headlen lower bound also
 # bounds the exact span. Strict thresholds add one without narrow overflow.
 checks=0
 for head in [0,1,13,14,255,256,65534,65535,2**32-1]:
  for threshold in [0,1,13,14,255,256,65534,65535]:
   for mask in [0xffffffff,0xfffffffe,0xff00ff00]:
    span=head&mask
    for predicate,original in [('uge',span>=threshold),('ugt',span>threshold),('ult',span<threshold),('ule',span<=threshold)]:
     strict=predicate in {'ugt','ule'};reject=head<threshold+strict
     result=(original and not reject) if predicate in {'uge','ugt'} else (original or reject)
     assert original==result,(head,threshold,mask,predicate)
     checks+=1
 report['synthetic_cases']=records;report['semantic_boundary_checks']=checks
 report['source_sha256']=hashlib.sha256((ROOT/'kprog/x86/packet_bounds_ir.cpp').read_bytes()).hexdigest()
 (HERE/'dynamic-span-checks.json').write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps(dict(synthetic=len(records),positive=sum(c['lowered'] for c in records.values()),semantic_boundary_checks=checks)))
