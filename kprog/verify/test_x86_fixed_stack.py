"""Fixed native stack coordinates retain MOV's saved value and tag."""
from pathlib import Path
from types import SimpleNamespace
from dataclasses import replace
import ctypes
import subprocess
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'x86'))
import trusted_specializer as spec
from verifier_shaping import append_x86_fixed_stack_load, x86_dead_reload_upper_bits, scalar_recovered_load
G=spec.gen
REGS=tuple(dict.fromkeys(r[0] for r in G.REGS.values()))
def state(sp):
 a=[None]*len(REGS);a[REGS.index('X86_RSP')]=sp
 return SimpleNamespace(aliases=a)
def render(states,operand='QWORD PTR [rsp+0x8]',dst='r13',scalar_low_word=False):
 i=G.NativeInsn(0x74da,'mov r13,[rsp+8]','mov',(dst,operand));lines=[]
 ok=append_x86_fixed_stack_load(lines,i,states,isa=G,stack_bytes=264,scalar_low_word=scalar_low_word)
 return ok,'\n'.join(lines)
class FixedStack(unittest.TestCase):
 def test_coordinates(self):
  ok,text=render([state(-264),state(-264)])
  self.assertTrue(ok);self.assertIn('STACK_READ(-256,',text)
  for states in ([],[state(None)],[state(False)],[state(-264),state(-256)]):
   self.assertEqual(render(states),(False,''))
 def test_unsupported_accesses(self):
  for mem,dst in [('QWORD PTR [rsp+0x108]','r13'),('QWORD PTR [rsp-8]','r13'),('DWORD PTR [rsp+8]','r13d'),('QWORD PTR [rbp+8]','r13'),('QWORD PTR [rsp+rax*1]','r13'),('QWORD PTR [rsp+8]','rsp')]:
   self.assertEqual(render([state(-264)],mem,dst),(False,''))
 def test_allocated_cell_selection(self):
  self.assertIn('X86_SIM_L_SV_TAG_GET(1)',render([state(-264)])[1])
 def test_undeclared_sv_cell_omits_sv_ptr(self):
  i=G.NativeInsn(0x74da,'mov r13,[rsp+8]','mov',('r13','QWORD PTR [rsp+0x8]'))
  lines=[]
  ok=append_x86_fixed_stack_load(lines,i,[state(-264)],isa=G,stack_bytes=264,stack_value_words={0,2})
  text='\n'.join(lines)
  self.assertTrue(ok)
  self.assertNotIn('X86_SIM_L_SV_PTR(1)',text)
  self.assertNotIn('X86_SIM_L_SV_TAG_GET(1)',text)
  for sp,operand in [(-248,'QWORD PTR [rsp-8]'),(-263,'QWORD PTR [rsp+8]')]:
   ok,text=render([state(sp)],operand)
   self.assertTrue(ok)
   self.assertIn('X86_SIM_L_STACK_VALUES_READ(',text)
   self.assertNotIn('__x86_fixed_tag',text)
 def test_proven_pointer_cell(self):
  st=state(-264);st.cell_tags={-256:64}
  ok,text=render([st])
  self.assertTrue(ok);self.assertIn('X86_SIM_L_SV_PTR(1), 6U)',text)
  self.assertNotIn('__x86_fixed_saved',text)
  st.cell_tags={-256:65}
  self.assertIn('__x86_fixed_saved',render([st])[1])
  st.cell_tags={-256:64};other=state(-264);other.cell_tags={-256:1}
  self.assertIn('__x86_fixed_saved',render([st,other])[1])
 def test_stack_arm_differential(self):
  self.compare_stack_arm(False)
 def test_scalar_word_arm_differential(self):
  self.compare_stack_arm(True)
 def test_pointer_cell_differential(self):
  self.compare_stack_arm(False,pointer=True)
 def compare_stack_arm(self,scalar_low_word,pointer=False):
  st=state(-264)
  if pointer:st.cell_tags={-256:64}
  _,text=render([st],scalar_low_word=scalar_low_word)
  prelude=r'''
#include <stdint.h>
typedef uint64_t __u64;
typedef uint8_t __u8;
#define X86_WIDTH_64 64
#define X86_WIDTH_32 32
#define X86_OP_MOV_LOAD 1
#define X86_R13 13
#define X86_SIM_TAG_SCALAR 0
#define X86_SIM_TAG_SPILLED_SCALAR 9
#define X86_SIM_TAG_SPILLED_U8 10
#define X86_SIM_TAG_SPILLED_U32 12
#define X86_SIM_TAG_RODATA 13
struct x86_sim_stack_value {void *pointer; unsigned char tag;};
static __u64 raw, result, reads; static unsigned char out_tag;
static struct x86_sim_stack_value saved;
static __u64 read_raw(int off,int width) {reads=reads*10+1;return raw;}
static struct x86_sim_stack_value read_saved(int off,int width) {reads=reads*10+2;return saved.tag>0 && saved.tag<10 ? saved : (struct x86_sim_stack_value){0};}
#define X86_SIM_L_STACK_INDEX(O) ((O)+264)
#define X86_SIM_L_STACK_READ(O,W) read_raw(O,W)
#define X86_SIM_L_STACK_VALUES_READ(O,W) read_saved(O,W)
#define X86_SIM_L_SV_TAG_GET(I) (reads=reads*10+2,saved.tag)
#define X86_SIM_L_SV_PTR(I) saved.pointer
#define X86_SIM_L_SAVED_NARROW_INTO(V,S,O,W) do {if ((S).tag>=10) (V)=(__u64)(uintptr_t)(S).pointer;}while(0)
#define X86_SIM_L_WRITE_REG_PTR_TAG(R,P,T) do {result=(__u64)(uintptr_t)(P);out_tag=(T);}while(0)
#define X86_SIM_L_WRITE_REG_WIDTH(R,V,W) do {result=(W)==32?(uint32_t)(V):(V);out_tag=0;}while(0)
'''
  reference=r'''
__u64 value=X86_SIM_L_STACK_READ(-256,64);
struct x86_sim_stack_value cell=X86_SIM_L_STACK_VALUES_READ(8,64);
int pointer=cell.tag!=0;
X86_SIM_L_SAVED_NARROW_INTO(value,cell,1,64);
if(pointer) X86_SIM_L_WRITE_REG_PTR_TAG(13,cell.pointer,cell.tag==9?0:cell.tag);
else X86_SIM_L_WRITE_REG_WIDTH(13,value,64);
'''
  setup='raw=a;saved.pointer=(void *)(uintptr_t)b;saved.tag=t;reads=0;'
  code=prelude
  for name,body in [('reference',reference),('fixed',text)]:
   observe=('if(t==0 || t==9 || t>=10) result=(__u64)(uint32_t)result;'
            if scalar_low_word and name=='reference' else '')
   code+='void '+name+'(__u64 a,__u64 b,unsigned char t,__u64 *out) {'+setup+body+observe+'out[0]=result;out[1]=out_tag;out[2]=reads;}\n'
  with tempfile.TemporaryDirectory() as td:
   p=Path(td)/'check.c';p.write_text(code)
   subprocess.run(['cc','-shared','-fPIC','-O2',str(p),'-o',str(p.with_suffix('.so'))],stdin=subprocess.DEVNULL,check=True,capture_output=True)
   lib=ctypes.CDLL(str(p.with_suffix('.so')))
   for t in ([6] if pointer else range(13)):
    for a in [0,1,0xffffffffffffffff,0x123456789abcdef0]:
     for b in [0,1,0xfedcba9876543210]:
      x=(ctypes.c_uint64*3)();y=(ctypes.c_uint64*3)()
      for name,out in [('reference',x),('fixed',y)]:
       f=getattr(lib,name);f.argtypes=[ctypes.c_uint64,ctypes.c_uint64,ctypes.c_ubyte,ctypes.POINTER(ctypes.c_uint64)];f(a,b,t,out)
      self.assertEqual(list(x)[:2],list(y)[:2]);self.assertEqual(y[2],1 if pointer else 12)
 def test_allocated_reader_uses_original_tag_filter(self):
  # Compile the actual saved-cell reader, including the allocation guard,
  # against the specialized fragment. Exercise every saved-tag class and
  # several allocated RSP coordinates, retaining volatile tag read order.
  header=(Path(__file__).resolve().parents[1]/'verifier_range_shaping.h').read_text()
  begin=header.index('#define X86_SIM_L_SV_READ_ONE(I)')
  end=header.index('#define X86_SIM_L_STACK_VALUES_READ_INTO',begin)
  macros=header[begin:end]
  begin=header.index('#define X86_SIM_L_STACK_VALUES_READ(INDEX, WIDTH)')
  end=header.index('/* Ordinary callees',begin)
  macros+=header[begin:end]
  prelude=r'''
#include <stdint.h>
typedef uint64_t __u64; typedef int64_t __s64; typedef uint8_t __u8;
#define X86_WIDTH_64 64
#define X86_WIDTH_32 32
#define X86_SIM_STACK_BYTES 264
#define X86_SIM_TAG_SCALAR 0
#define X86_SIM_TAG_SPILLED_U8 10
#define X86_SIM_TAG_SPILLED_U32 12
#define X86_SIM_TAG_RODATA 13
struct x86_sim_stack_value {void *pointer; unsigned char tag;};
static unsigned char tag; static __u64 pointer,reads; static __s64 sp;
static unsigned char get_tag(int i) {reads=reads*10+2;return tag;}
#define X86_SIM_L_SV_TAG_GET(I) get_tag(I)
#define X86_SIM_L_SV_PTR(I) ((void *)(uintptr_t)pointer)
#define X86_SIM_L_EFFECTIVE_WIDTH(W) (W)
#define X86_SIM_L_SPILLED_NARROW_TAG(W) X86_SIM_TAG_SCALAR
#define X86_SIM_L_STACK_SP() sp
#define X86_SIM_L_STACK_INDEX(O) ((O)+264)
'''
  prelude+='#define X86_SIM_L_SV_EACH(F) '+' '.join('F('+str(i)+')' for i in range(33))+'\n'
  fragment=render([state(-264)])[1]
  start=fragment.index('struct x86_sim_stack_value __x86_fixed_saved')
  end=fragment.index('X86_SIM_L_SAVED_NARROW_INTO')
  specialized=fragment[start:end]+'struct x86_sim_stack_value result=__x86_fixed_saved;'
  code=prelude+macros
  for name,body in [('reference','struct x86_sim_stack_value result=X86_SIM_L_STACK_VALUES_READ(8,64);'),('fixed',specialized)]:
   code+='void '+name+'(unsigned char t,__u64 p,__s64 s,__u64 *out) {tag=t;pointer=p;sp=s;reads=0;'+body+'out[0]=result.tag;out[1]=(__u64)(uintptr_t)result.pointer;out[2]=reads;}\n'
  with tempfile.TemporaryDirectory() as td:
   p=Path(td)/'reader.c';p.write_text(code)
   subprocess.run(['cc','-shared','-fPIC','-O2',str(p),'-o',str(p.with_suffix('.so'))],stdin=subprocess.DEVNULL,check=True,capture_output=True)
   lib=ctypes.CDLL(str(p.with_suffix('.so')))
   for tag in range(16):
    for ptr in [0,1,0xfedcba9876543210]:
     for sp in [-264,-256]:
      x=(ctypes.c_uint64*3)();y=(ctypes.c_uint64*3)()
      for name,out in [('reference',x),('fixed',y)]:
       f=getattr(lib,name);f.argtypes=[ctypes.c_ubyte,ctypes.c_uint64,ctypes.c_int64,ctypes.POINTER(ctypes.c_uint64)];f(tag,ptr,sp,out)
      self.assertEqual(list(x)[:2],list(y)[:2]);self.assertEqual(y[2],2)
 def test_scalar_recovery_selection(self):
  from x86_abi import TAG_SCALAR, TAG_MAP_VALUE
  i=G.NativeInsn(1,'mov r8,[rdi]','mov',('r8','QWORD PTR [rdi]'))
  def incoming(tag):
   tags=[TAG_SCALAR]*len(REGS);tags[REGS.index('X86_RDI')]=tag
   return SimpleNamespace(tags=tags)
  def lower(states,ins=i):return scalar_recovered_load(ins,states,isa=G,scalar_tag=TAG_SCALAR)
  scalar=incoming(TAG_SCALAR)
  text=lower([scalar,scalar]);self.assertIn('x86_sim_inline_scalar_fault_load',text)
  self.assertNotIn('if (',text);self.assertIn('X86_WIDTH_64',text)
  for states in [[],[incoming(TAG_MAP_VALUE)],[scalar,incoming(TAG_SCALAR|TAG_MAP_VALUE)]]:
   self.assertIsNone(lower(states))
  self.assertIsNone(lower([scalar],replace(i,operands=('r8','QWORD PTR [rsp]'))))
  self.assertIsNone(lower([scalar],replace(i,operands=('rsp','QWORD PTR [rdi]'))))
 def test_scalar_recovery_partial_and_signed(self):
  from x86_abi import TAG_SCALAR
  states=[SimpleNamespace(tags=[TAG_SCALAR]*len(REGS))]
  for op,dst,src,signed in [('mov','ah','BYTE PTR [rdi]',0),('movsx','eax','BYTE PTR [rdi]',1),('mov','eax','DWORD PTR [rdi]',0)]:
   i=G.NativeInsn(1,op,op,(dst,src))
   text=scalar_recovered_load(i,states,isa=G,scalar_tag=TAG_SCALAR)
   self.assertIn('x86_sim_inline_scalar_fault_load',text)
   self.assertIn(f', {signed}, X86_MEM_AUX(',text)
 def test_native_upper_bit_effects(self):
  def ins(pc,op,args,reads=(),writes=()):
   return G.NativeInsn(pc,op,op,tuple(args),effects=SimpleNamespace(reads=reads,writes=writes))
  load=ins(1,'mov',['r14','QWORD PTR [rsp+0x10]'])
  low=ins(2,'cmp',['r14d','0x4000'],reads=(('X86_R14',0xffffffff),))
  kill=ins(3,'xor',['r14d','r14d'],writes=(('X86_R14',0xffffffffffffffff),))
  self.assertIn(1,x86_dead_reload_upper_bits([load,low,kill],isa=G))
  high=replace(low,effects=SimpleNamespace(reads=(('X86_R14',1<<40),),writes=()))
  self.assertNotIn(1,x86_dead_reload_upper_bits([load,high,kill],isa=G))
  partial=replace(kill,effects=SimpleNamespace(reads=(),writes=(('X86_R14',0xff),)))
  self.assertNotIn(1,x86_dead_reload_upper_bits([load,low,partial,replace(high,addr=4)],isa=G))
  for op in ['call','ret']:
   self.assertNotIn(1,x86_dead_reload_upper_bits([load,ins(2,op,['0x20']),kill],isa=G))
  self.assertNotIn(1,x86_dead_reload_upper_bits([load,replace(low,effects=None),kill],isa=G))
 def test_native_upper_bits_both_successors(self):
  def ins(pc,op,args,reads=(),writes=()):
   return G.NativeInsn(pc,op,op,tuple(args),effects=SimpleNamespace(reads=reads,writes=writes))
  seq=[ins(1,'mov',['r14','QWORD PTR [rsp+0x10]']),ins(2,'jne',['4']),
       ins(3,'xor',['r14d','r14d'],writes=(('X86_R14',0xffffffffffffffff),)),
       ins(4,'mov',['rax','r14'],reads=(('X86_R14',0xffffffffffffffff),))]
  self.assertNotIn(1,x86_dead_reload_upper_bits(seq,isa=G))
if __name__=='__main__':unittest.main()
