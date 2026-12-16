"""Catch interval loss between native AND and a typed pointer ADD."""
import ctypes
import importlib.util
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'arm64/micro-prog')]
spec=importlib.util.spec_from_file_location('masked_add_isa',ROOT/'arm64/micro-prog/generate_micro_sim_proofs.py')
G=importlib.util.module_from_spec(spec);sys.modules[spec.name]=G;spec.loader.exec_module(G)
from verifier_shaping import Arm64RangeProvenance


def lower(mask=1023,dst='x0',base='x21',*,incoming=(),take_address=False):
    operations=[('and',('x8','x8','#'+hex(mask))),('add',(dst,base,'x8')),('ret',())]
    if take_address:operations.append(('adr',('x30','4')))
    insns=[G.NativeInsn(n*4,op,args,'')for n,(op,args)in enumerate(operations)]
    ranges=Arm64RangeProvenance(G,insns,set(incoming),{}, {},{0,4,8},{0:4,4:8},{},{},packet=False,bindings=[],source_states={})
    lines=[];fused=set();changed=ranges.append_access_range(lines,0,fused)
    return changed,lines,fused


def test_masked_add_uses_one_native_and_value_across_pointer_dispatch():
    changed,lines,fused=lower()
    text='\n'.join(lines)
    assert changed and fused=={4}
    assert text.count('& 1023ULL')==1
    assert 'KPROG_PTR_ADD64_BITS(ARM64_SIM_L_READ_REG_PTR(ARM64_X21), __a64_mask_add_value)'in text
    assert 'ARM64_SIM_L_WRITE_REG_WIDTH(ARM64_X8, __a64_mask_add_value, ARM64_WIDTH_64)'in text
    # Neither an independent ADD entry nor a base overwritten by AND is fused.
    assert lower(incoming={4})==(False,[],set())
    assert lower(base='x8')==(False,[],set())
    assert lower(take_address=True)==(False,[],set())


def test_rendered_masked_add_retains_all_registers_tags_flags_and_wrap(tmp_path):
    masks=[1,1023,0xffffffff,0xffff0000ffff0000,1<<63]
    destinations=['x0','x8','x21']
    definitions='''#include <stdint.h>
#define __u64 uint64_t
#define __u8 uint8_t
#define ARM64_WIDTH_64 8
#define ARM64_ALU_ADD 0
#define ARM64_SIM_TAG_SCALAR 1
struct state { uint64_t r[32]; uint8_t tags[32]; uint64_t flags; };
#define ARM64_SIM_L_READ_REG(reg) (s->r[reg])
#define ARM64_SIM_L_READ_REG_PTR(reg) ((void *)(uintptr_t)s->r[reg])
#define ARM64_SIM_L_REG_TAG(reg) (s->tags[reg])
#define ARM64_SIM_L_WRITE_REG_WIDTH(reg,value,width) do { s->r[reg]=(value);s->tags[reg]=ARM64_SIM_TAG_SCALAR; } while(0)
#define ARM64_SIM_L_WRITE_REG_PTR_TAG(reg,value,tag) do { s->r[reg]=(uint64_t)(uintptr_t)(value);s->tags[reg]=(tag); } while(0)
'''
    definitions+='\n'.join(f'#define ARM64_X{n} {n}'for n in range(32))+'\n'
    definitions+='#include "'+str(ROOT/'formal/generated/ptr_add.h')+'"\n'
    definitions+='#include "'+str(ROOT/'formal/generated/arm64_alu_handler.h')+'"\n'
    functions=[]
    for n,mask in enumerate(masks):
        for d,dst in enumerate(destinations):
            changed,lines,_=lower(mask,dst)
            assert changed
            functions.append(f'void run_{n}_{d}(struct state *s) {{\n'+ '\n'.join(lines)+'\n}')
    source=tmp_path/'masked-add.c';library=tmp_path/'masked-add.so'
    source.write_text(definitions+'\n'.join(functions))
    subprocess.run(['cc','-std=gnu11','-shared','-fPIC','-O2',str(source),'-o',str(library)],check=True,capture_output=True)
    class State(ctypes.Structure):
        _fields_=[('r',ctypes.c_uint64*32),('tags',ctypes.c_uint8*32),('flags',ctypes.c_uint64)]
    module=ctypes.CDLL(str(library))
    for n,mask in enumerate(masks):
        for d,dst in enumerate(destinations):
            for value in [0,1,1023,0xffffffffffffffff]:
                for base in [0,4096,0xfffffffffffff000]:
                    for tag in [1,3,4,5,6]:
                        state=State();state.r[8]=value;state.r[21]=base;state.tags[8]=4;state.tags[21]=tag;state.flags=0xf1234567
                        expected=State.from_buffer_copy(state)
                        expected.r[8]=value&mask;expected.tags[8]=1
                        expected.r[int(dst[1:])]=(base+(value&mask))&0xffffffffffffffff
                        expected.tags[int(dst[1:])]=tag
                        function=getattr(module,f'run_{n}_{d}');function.argtypes=[ctypes.POINTER(State)]
                        function(ctypes.byref(state))
                        assert bytes(state)==bytes(expected),(mask,dst,value,base,tag)
