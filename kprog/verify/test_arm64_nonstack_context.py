"""Catch unrelated callbacks erasing top-level facts and unscaled stack dispatch."""
from pathlib import Path
import importlib.util
import sys
import pytest

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'arm64/micro-prog')]
spec=importlib.util.spec_from_file_location('context_scope_isa',ROOT/'arm64/micro-prog/generate_micro_sim_proofs.py')
G=importlib.util.module_from_spec(spec);sys.modules[spec.name]=G;spec.loader.exec_module(G)
from arm64_abi import collect_layout
from verifier_shaping import Arm64RangeProvenance


def access(op='stur',*,source='#0x100',same_pc=False,callback=True,base='x22'):
    dst='x8'if op in {'ldur','ldursw'}else'w8'
    if op in {'stur','sturb','sturh'}:dst='w8'
    instructions=[G.NativeInsn(0,'mov',('x22',source),''),
                  G.NativeInsn(4,op,(dst,f'[{base}, #63]'),''),
                  G.NativeInsn(8,'ret',(),'')]
    states={};collect_layout(instructions,{},G,source_states=states)
    if callback:states[((64,),4 if same_pc else 64)]=states[(),4]
    ranges=Arm64RangeProvenance(G,instructions,set(),{},{},{0,4,8},{0:4,4:8},{},{},packet=False,bindings=[],source_states=states)
    lines=[];changed=ranges.append_access_range(lines,1,set())
    original=[];G.calls.append_insn(original,instructions[1],{0,4,8},8,None,{},{})
    return ranges,changed,lines,original


@pytest.mark.parametrize('op',['ldur','ldurb','ldurh','stur','sturb','sturh'])
def test_unrelated_callback_keeps_nonstack_fact_and_unchanged_access(op):
    ranges,changed,lines,original=access(op)
    assert 4 in ranges.nonstack_states
    assert changed
    assert [line for line in lines if not line.startswith('#')]==original
    assert [line for line in lines if line.startswith('#define')]==[
        '#define ARM64_SIM_L_KNOWN_NONSTACK_BASE ARM64_X22',
        '#define ARM64_SIM_L_KNOWN_NONSTACK_BASE (-1)']


@pytest.mark.parametrize('options',[{'same_pc':True},{'source':'sp'},{'source':'x30'},{'base':'sp'}])
def test_shared_context_stack_and_ghost_addresses_retain_dispatch(options):
    ranges,changed,lines,_=access(**options)
    assert not changed and not lines
    if options.get('same_pc'):assert 4 not in ranges.nonstack_states
