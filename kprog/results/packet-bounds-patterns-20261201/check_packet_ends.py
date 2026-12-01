"""Offline IR regressions for the shared native SKB endpoint identity."""
from pathlib import Path
import subprocess,json,hashlib
ROOT=Path('/workspaces/repository');HERE=Path(__file__).resolve().parent
RAW=Path('/workspaces/kprog-raw/perf/packet-bounds-patterns-20261201')
TMP=Path('/var/tmp/kprog-tmp/perf/packet-bounds-patterns-20261201/ends')
TMP.mkdir(parents=True,exist_ok=True)
TOOL=ROOT/'runner/build-llvmbpf/native_loader/packet-bounds'
def cb_store(width,offset=48,context='%ctx',broken=False):
 code='$0 = $2';constraints='=&r,r,r';args=[f'ptr {context}','i64 0']
 for byte in range(width):
  if byte:code+=chr(92)+'0A$0 >>= '+('7' if broken else '8')
  code+=chr(92)+'0A*(u8 *)($1 + $'+str(byte+3)+') = $0'
  constraints+=',i';args.append('i64 '+str(offset+byte))
 return '%cb = call i64 asm sideeffect "'+code+'", "'+constraints+',~{memory}"('+', '.join(args)+')'
def cb_read(width,offset=48,context='%ctx',broken=False):
 code='$0 = *(u8 *)($2 + $3)';constraints='=&r,=&r,r';args=[f'ptr {context}']
 for byte in range(width):
  if byte:code+=chr(92)+'0A$1 = *(u8 *)($2 + $'+str(byte+3)+')'+chr(92)+'0A$1 <<= '+str(7*byte if broken else 8*byte)+chr(92)+'0A$0 |= $1'
  constraints+=',i';args.append('i64 '+str(offset+byte))
 return '%cb = call {i64, i64} asm sideeffect "'+code+'", "'+constraints+',~{memory}"('+', '.join(args)+')'
cases={
 'fresh':{},'commuted':dict(commute=True),'frozen_registers':dict(frozen=True),
 'fresh_after_helper':dict(before='call void @mutate(ptr %ctx)'),
 'lookup_preserves_packet':dict(middle='%lookup = call ptr inttoptr (i64 1 to ptr)(ptr %other, ptr %ctx)'),
 'pull_data_barrier':dict(middle='%pull = call i64 inttoptr (i64 39 to ptr)(ptr %ctx, i32 34)',expected=0),
 'store_bytes_barrier':dict(middle='%store = call i64 inttoptr (i64 9 to ptr)(ptr %ctx, i32 0, ptr %other, i32 4, i64 0)',expected=0),
 'tail_transfer_barrier':dict(middle='%tail = call i64 inttoptr (i64 12 to ptr)(ptr %ctx, ptr %other, i32 0)',expected=0),
 'cb_u8':dict(middle=cb_store(1)),
 'cb_u16':dict(middle=cb_store(2)),
 'cb_u32':dict(middle=cb_store(4)),
 'cb_u64':dict(middle=cb_store(8)),
 'cb_last_valid_byte':dict(middle=cb_store(8,60)),
 'cb_before_start':dict(middle=cb_store(1,47),expected=0),
 'cb_crosses_end':dict(middle=cb_store(8,61),expected=0),
 'cb_other_context':dict(middle=cb_store(8,48,'%other'),expected=0),
 'cb_wrong_template':dict(middle=cb_store(8,48,broken=True),expected=0),
 'cb_wrong_width':dict(middle=cb_store(3),expected=0),
 'cb_packet_field':dict(middle=cb_store(4,76),expected=0),
 'cb_read_u8':dict(middle=cb_read(1)),
 'cb_read_u16':dict(middle=cb_read(2)),
 'cb_read_u32':dict(middle=cb_read(4)),
 'cb_read_u64':dict(middle=cb_read(8)),
 'cb_read_last_valid_byte':dict(middle=cb_read(8,60)),
 'cb_read_before_start':dict(middle=cb_read(1,47),expected=0),
 'cb_read_crosses_end':dict(middle=cb_read(8,61),expected=0),
 'cb_read_other_context':dict(middle=cb_read(4,48,'%other'),expected=0),
 'cb_read_wrong_template':dict(middle=cb_read(4,48,broken=True),expected=0),
 'cb_read_wrong_width':dict(middle=cb_read(3),expected=0),
 'cb_read_packet_field':dict(middle=cb_read(4,76),expected=0),
 'private_store':dict(middle='%slot = alloca i64\nstore i64 9, ptr %slot'),
 'private_arena_store':dict(globaldef='@arena = internal global [64 x i8] zeroinitializer, section ".bss.kprog_stack"',middle='store volatile i8 0, ptr getelementptr ([64 x i8], ptr @arena, i64 0, i64 20)'),
 'private_arena_index':dict(globaldef='@arena = internal global [64 x i8] zeroinitializer, section ".bss.kprog_stack"',middle='%index = zext i1 %choice to i64\n%slot = getelementptr [64 x i8], ptr @arena, i64 0, i64 %index\nstore volatile i8 0, ptr %slot'),
 'external_arena_store':dict(globaldef='@arena = external global [64 x i8], section ".bss.kprog_stack"',middle='store volatile i8 0, ptr @arena',expected=0),
 'other_section_store':dict(globaldef='@arena = internal global [64 x i8] zeroinitializer, section ".bss.user"',middle='store volatile i8 0, ptr @arena',expected=0),
 'arena_or_context_store':dict(globaldef='@arena = internal global [64 x i8] zeroinitializer, section ".bss.kprog_stack"',middle='%slot = select i1 %choice, ptr @arena, ptr %ctx\nstore volatile i8 0, ptr %slot',expected=0),
 'stale_after_helper':dict(middle='call void @mutate(ptr %ctx)',expected=0),
 'stale_data_only':dict(after_data='call void @mutate(ptr %ctx)',expected=0),
 'wrong_data_field':dict(data=72,expected=0),
 'wrong_length_field':dict(length=108,expected=0),
 'wrong_nonlinear_field':dict(nonlinear=120,expected=0),
 'wrong_context':dict(context='%other',expected=0),
 'signed_headlen':dict(extension='sext',expected=0),
 'reversed_headlen':dict(reverse=True,expected=0),
 'xdp_section':dict(section='xdp',expected=0),
 'one_mutating_predecessor':dict(diamond=True,expected=0),
 'wide_headlen':dict(wide=True),
 'wide_masked_headlen':dict(wide=True,mask=4294967295),
 'inexact_masked_end':dict(wide=True,mask=4294967294,expected=0),
}
results={}
for name,c in cases.items():
 start='%start'
 difference='%length, %nonlinear' if not c.get('reverse') else '%nonlinear, %length'
 preamble=f"""
target triple = "bpfel"
{c.get('globaldef','')}
declare ptr @bpf_cast_to_kern_ctx(ptr) section ".ksyms"
declare void @mutate(ptr)
define i64 @packet_end(ptr %ctx, ptr %other, i1 %choice) section "{c.get('section','tc')}" {{
entry:
 {c.get('before','')}
 %start = call i64 asm sideeffect "$0 = *(u32 *)($1 + $2)", "=r,r,i,~{{memory}}"(ptr {c.get('context','%ctx')}, i64 {c.get('data',76)})
 {c.get('after_data','')}
 %kernel = call ptr @bpf_cast_to_kern_ctx(ptr %ctx)
 %length64 = call i64 asm sideeffect "$0 = *(u32 *)($1 + $2)", "=r,r,i,~{{memory}}"(ptr %kernel, i64 {c.get('length',112)})
 %length = trunc i64 %length64 to i32
 %nonlinear64 = call i64 asm sideeffect "$0 = *(u32 *)($1 + $2)", "=r,r,i,~{{memory}}"(ptr %kernel, i64 {c.get('nonlinear',116)})
 %nonlinear = trunc i64 %nonlinear64 to i32
 %headlen = sub i32 {difference}
 %wide = {c.get('extension','zext')} i32 %headlen to i64
 {c.get('middle','')}
"""
 if c.get('frozen'):
  preamble+=' %saved = freeze i64 %start\n';start='%saved'
 if c.get('diamond'):
  preamble+=' br i1 %choice, label %a, label %b\na:\n call void @mutate(ptr %ctx)\n br label %join\nb:\n br label %join\njoin:\n'
 args='%wide, '+start if c.get('commute') else start+', %wide'
 if c.get('wide'):
  preamble=preamble.replace(' %headlen = sub i32 '+difference, ' %headlen = sub i64 %length64, %nonlinear64').replace(" %wide = zext i32 %headlen to i64", " %wide = and i64 %headlen, "+str(c.get('mask',18446744073709551615)))
 preamble+=' %reload = call i64 asm sideeffect "$0 = *(u32 *)($1 + $2)", "=r,r,i,~{memory}"(ptr %ctx, i64 76)\n'
 text=preamble+f' %end = add i64 {args}\n %answer = add i64 %end, %reload\n ret i64 %answer\n}}\n'
 source=TMP/(name+'.ll');source.write_text(text)
 out=TMP/(name+'.bc')
 run=subprocess.run([str(TOOL),str(source),'-o',str(out)],stdin=subprocess.DEVNULL,capture_output=True,text=True)
 assert run.returncode==0,(name,run.stderr)
 expected=c.get('expected',1)
 assert f'native SKB packet endpoints canonicalized={expected}\n' in run.stderr,(name,run.stderr)
 listing=subprocess.check_output(['llvm-dis-18',str(out),'-o','-'],text=True)
 assert ('%native_packet_end =' in listing)==bool(expected),name
 if name.startswith('cb_') or 'arena' in name or name=='other_section_store':
  assert f'packet data reload values unified={expected}\n' in run.stderr,(name,run.stderr)
 results[name]=dict(expected=expected,source_sha256=hashlib.sha256(text.encode()).hexdigest(),
  lowered_ir_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),diagnostic=run.stderr)
 # Preserve compact exact source/rewrite text and diagnostics as durable raw,
 # not a second compiler or a root product.
 (RAW/(name+'.input.ll')).write_text(text)
 (RAW/(name+'.lowered.ll')).write_text(listing)
 (RAW/(name+'.stderr')).write_text(run.stderr)
# Preserve unsigned modular headlen semantics under the frozen valid-SKB
# invariant 0 <= data_len <= len and no pointer wrap through valid packet data.
for length in [0,1,13,14,34,65535,2**32-1]:
 for nonlinear in {0,length//2,length}:
  for data in [0,0xffff800000001000]:
   assert data+((length-nonlinear)&0xffffffff)==data+length-nonlinear
report=dict(cases=results,tool_sha256=hashlib.sha256(TOOL.read_bytes()).hexdigest(),
 source_sha256=hashlib.sha256((ROOT/'kprog/x86/packet_bounds_ir.cpp').read_bytes()).hexdigest(),
 raw=str(RAW),scope=f'{len(results)} offline IR positive/negative cases; host compiler only, no target execution, no B load/guest/root. This identity is common to both native ISA generators; XDP/non-SKB and unproven/stale captures remain unchanged.')
(HERE/'packet-end-checks.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(dict(cases=len(results),rewritten=sum(v['expected'] for v in results.values()))))
