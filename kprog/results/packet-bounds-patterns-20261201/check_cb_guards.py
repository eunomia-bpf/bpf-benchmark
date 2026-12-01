"""Recorded Cilium guard with intervening native context bookkeeping."""
from pathlib import Path
from collections import OrderedDict
from dataclasses import replace
import sys,subprocess,json,re,hashlib
ROOT=Path('/workspaces/repository');HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'kprog/arm64/micro-prog'))
import generate_micro_sim_proofs as g
TMP=Path('/var/tmp/kprog-tmp/perf/packet-bounds-patterns-20261201/'+('stack' if '--stack-spills' in sys.argv else 'cb'))
TMP.mkdir(parents=True,exist_ok=True)
RAW=Path('/workspaces/kprog-raw/perf/packet-bounds-patterns-20261201')
native=ROOT/'vendor/build/native-bpf/arm64/stage/cilium/bpf_lxc.native.o'
listing=subprocess.check_output(['aarch64-linux-gnu-objdump','-dr','--disassemble=tail_ipv4_policy',str(native)],text=True)
body=g.parse_flat_instructions(listing)
def pick(op,args):return next(i for i in body if i.mnemonic==op and i.operands==args)
spec=[('ldp',('w8','w9','[x0, #112]')),('mov',('x19','x0')),
 ('sub',('w8','w8','w9')),('cmp',('w8','#0x22')),
 ('str',('wzr','[x0, #48]')),('str',('xzr','[x0, #56]'))]
stack='--stack-spills' in sys.argv
if stack:
 spec.insert(0,('sub',('sp','sp','#0x120')))
 spec.insert(4,('stur',('xzr','[sp, #86]')))
 spec.insert(6,('str',('xzr','[sp, #80]')))
original=[pick(op,args) for op,args in spec]
fixture=[replace(i,addr=0x100+j*4) for j,i in enumerate(original)]
def ins(addr,op,*args):return g.NativeInsn(addr,op,tuple(args),op+' '+', '.join(args))
branch=0x100+len(original)*4;target=branch+12
fixture += [ins(branch,'b.cs',hex(target)),ins(branch+4,'mov','w0','#0'),ins(branch+8,'ret'),
 replace(pick('ldr',('x24','[x19, #208]')),addr=target),
 replace(pick('ldrh',('w22','[x24, #20]')),addr=target+4),
 ins(target+8,'mov','w0','w22'),ins(target+12,'ret')]
assert g.entry_skb_headlen_branch(fixture,set()) is None
text=g.render_program('cb_guard','entry',OrderedDict(entry=fixture),'tc')
text=text.replace('#include "../arm64_sim_local_bpf.h"','#include "'+str(ROOT/'kprog/arm64/arm64_sim_local_bpf.h')+'"')
source=TMP/'guard.bpf.c';source.write_text(text)
bc=TMP/'guard.bc'
cmd=['clang-18','-w','-g','-O2','-target','bpf','-D__TARGET_ARCH_arm64',
 '-I'+str(ROOT/'vendor/libbpf/include/uapi'),'-I'+str(ROOT/'vendor/libbpf/src'),
 '--sysroot='+str(ROOT/'.cache/qemu-arm64-root'),'-I'+str(ROOT/'.cache/qemu-arm64-root/usr/include/aarch64-linux-gnu'),
 '-emit-llvm','-c',str(source),'-o',str(bc)]
subprocess.run(cmd,stdin=subprocess.DEVNULL,check=True)
ir=subprocess.check_output(['llvm-dis-18',str(bc),'-o','-'],text=True)
prefix='stack' if stack else 'cb'
(RAW/(prefix+'-native.disassembly')).write_text(listing);(RAW/(prefix+'-input.ll')).write_text(ir)
tool=ROOT/'runner/build-llvmbpf/native_loader/packet-bounds'
run=subprocess.run([str(tool),str(bc),'-o',str(TMP/'after.bc')],stdin=subprocess.DEVNULL,capture_output=True,text=True)
assert run.returncode==0,run.stderr
count=int(re.search(r'packet length predicates lowered=(\d+)',run.stderr)[1])
expected=0 if '--before-fix' in sys.argv else 1
unified=int(re.search(r'packet data reload values unified=(\d+)',run.stderr)[1])
assert count==(0 if stack and expected==0 else 1) and unified==expected,run.stderr
report=dict(lowered=count,data_reloads_unified=unified,expected_unified=expected,original_slice=[dict(pc=hex(i.addr),instruction=i.raw) for i in original],
 input_sha256=hashlib.sha256(bc.read_bytes()).hexdigest(),native_object_sha256=hashlib.sha256(native.read_bytes()).hexdigest(),
 diagnostic=run.stderr,stack_spills=stack,scope='Actual tail_ipv4_policy LDP/SUB/CMP and 4/8-byte CB stores, diagnostic slice with relocated labels and direct return after first read. No full P/verifier/target execution.')
out=HERE/(prefix+'-before.json') if expected==0 else HERE/(prefix+'-checks.json')
out.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(dict(lowered=count,unified=unified,expected_unified=expected)));
