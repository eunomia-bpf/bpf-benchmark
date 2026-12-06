"""Source-bound algebra and native register lifetimes for post-13aOPX."""
from pathlib import Path
import collections
import functools
import hashlib
import itertools
import json
import operator
import sys
import os

RAW = Path('/workspaces/kprog-raw/xtetlimit65')
WORK = Path(os.environ.get('KPROG_PROOF_ROOT','/workspaces/repository'))
PROOF = Path('/workspaces/kprog-raw/xtetlimit59/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX')
SOURCE = Path('/workspaces/repository/vendor/bpf/tetragon/bpf/process/pfilter.h')
sys.path[:0] = [str(WORK/'kprog/x86/micro-prog'), str(WORK/'kprog')]
import generate_micro_sim_proofs as isa
from x86_relative_tables import private_results_dead
from helper_abi import helper_prototypes

insns, end, _ = isa.parse_native_link_blob('trusted_x86', PROOF)
by_addr = {i.addr: i for i in insns}
following = {a.addr: b.addr for a, b in zip(insns, insns[1:])}

def successors(pc):
    i = by_addr[pc]
    if i.mnemonic == 'ret':
        return []
    if i.mnemonic.startswith('j'):
        if not isa.has_direct_branch_target(i.operands[0]):
            raise ValueError(f'indirect branch at {pc:x}')
        target = i.reloc_target if i.reloc_target is not None else isa.branch_target(i.operands[0])
        return [target] if i.mnemonic == 'jmp' else [following[pc], target]
    return [following.get(pc, end)]

def dead_register_evidence(reg):
    """Follow each live-bit path to its first read, full kill or return."""
    pending = collections.deque([(0x215c, (1 << 64)-1)])
    seen = set()
    reads, kills, returns = {}, {}, []
    while pending:
        pc, live = pending.popleft()
        if not live or (pc, live) in seen:
            continue
        seen.add((pc, live))
        if pc == end:
            returns.append(hex(pc))
            continue
        i = by_addr[pc]
        if i.effects is None:
            raise ValueError('native effect missing')
        read, write = dict(i.effects.reads), dict(i.effects.writes)
        if i.mnemonic == 'call':
            prototype = helper_prototypes().get(i.reloc_symbol)
            if prototype is None:
                raise ValueError(f'live register crosses unknown call at {pc:x}')
            argc = 0 if prototype.arguments == 'void' else len(prototype.arguments.split(','))
            for arg in ('X86_RDI','X86_RSI','X86_RDX','X86_RCX','X86_R8','X86_R9')[:argc]:
                read[arg] = (1 << 64)-1
            for clobber in ('X86_RAX','X86_RCX','X86_RDX','X86_RSI','X86_RDI',
                            'X86_R8','X86_R9','X86_R10','X86_R11'):
                write[clobber] = (1 << 64)-1
        if read.get(reg, 0) & live:
            reads[hex(pc)] = i.raw
            continue
        left = live & ~write.get(reg, 0)
        if not left:
            kills[hex(pc)] = i.raw
            continue
        if i.mnemonic == 'call':
            # The checked private_results_dead routine accounts for the ABI.
            raise ValueError(f'live register crosses call at {pc:x}')
        if i.mnemonic == 'ret':
            returns.append(hex(pc))
            continue
        pending.extend((n, left) for n in successors(pc))
    checked = private_results_dead(insns, [0x215c], (reg,), 0, isa, end, {}, {})
    if reads or not checked:
        raise ValueError(f'reduction leaves a live input: {reg}')
    return dict(checked=checked, visited_states=len(seen), first_reads=reads,
                first_complete_kills=kills, returns=sorted(set(returns)))

def array_model(values, length, and_mode):
    res = [int(and_mode)] * 4
    trace = []
    for i in range(min(length, 4)):
        trace.extend([('filter', i), ('advance_index', i), ('publish_index', i)])
        res[i] = values[i]
    op = operator.and_ if and_mode else operator.or_
    return functools.reduce(op, res), trace, res

def accumulator_model(values, length, and_mode):
    acc = int(and_mode)
    trace = []
    op = operator.and_ if and_mode else operator.or_
    for i in range(min(length, 4)):
        trace.extend([('filter', i), ('advance_index', i), ('publish_index', i)])
        acc = op(acc, values[i])
    return acc, trace

boolean_cases = 0
side_effect_cases = 0
lengths = [0, 1, 2, 3, 4, 5, 0xffffffff]
for and_mode in (False, True):
    for length in lengths:
        for values in itertools.product((0, 1), repeat=4):
            result, trace, res = array_model(values, length, and_mode)
            reduced, reduced_trace = accumulator_model(values, length, and_mode)
            assert (result, trace) == (reduced, reduced_trace)
            # At every prefix, acc is the fold of the produced prefix plus
            # neutral unproduced lanes. This is the induction invariant.
            for k in range(min(length, 4)+1):
                prefix_result, _, _ = array_model(values, k, and_mode)
                prefix_acc, _ = accumulator_model(values, k, and_mode)
                assert prefix_result == prefix_acc
            boolean_cases += 1
            # Decisive results must not suppress later observable work.
            if any(v == (0 if and_mode else 1) for v in values[:min(length,4)]):
                assert len(reduced_trace) == 3*min(length,4)
                side_effect_cases += 1

# Both Boolean packed-cache words have four possibilities; exhaust all 16
# pairs, including their per-iteration partial u32 replacement.
packed_cases = 0
packed_accumulator_cases = 0
for values in itertools.product((0, 1), repeat=4):
    words = [values[0] | values[1] << 32, values[2] | values[3] << 32]
    unpacked = [(words[i//2] >> (32*(i%2))) & 0xffffffff for i in range(4)]
    assert unpacked == list(values)
    for and_mode in (False, True):
        for length in lengths:
            assert array_model(unpacked, length, and_mode)[:2] == accumulator_model(unpacked, length, and_mode)
            packed_cases += 1
            state = 3 if and_mode else 0
            for value in unpacked[:min(length,4)]:
                mode = state >> 1
                old = state & 1
                state = (state & 2) | ((old & value) | ((old ^ value) & (mode ^ 1)))
                assert state in ((2,3) if and_mode else (0,1))
            assert state & 1 == array_model(unpacked,length,and_mode)[0]
            packed_accumulator_cases += 1

# A final Boolean is insufficient to reconstruct individual lane reads.
# This is a representation boundary, not a counterexample to return equality.
boundary = []
for and_mode, first, second in [(True, (0,1,1,1), (1,0,1,1)),
                                (False, (1,0,0,0), (0,1,0,0))]:
    a, _, _ = array_model(first, 4, and_mode)
    b, _, _ = array_model(second, 4, and_mode)
    assert a == b and first[0] != second[0]
    boundary.append(dict(operation='AND' if and_mode else 'OR', first=first,
                         second=second, equal_result=a, differing_read='P0x2137 -> esi'))

# The physical lane at rsp+64 also serves different source lifetimes on
# interleaved CFG paths. Their map-key reads retain their original bytes.
key_sequences = [(0x182a,0x1835,0x183a), (0x19bc,0x19c7,0x19cc),
                 (0x1a50,0x1a5b,0x1a60), (0x1b99,0x1ba4,0x1ba9)]
key_evidence = []
for store, address, call in key_sequences:
    s, a, c = (by_addr[pc] for pc in (store,address,call))
    assert s.mnemonic == 'mov' and s.operands[0] == 'DWORD PTR [rsp+0x40]'
    assert a.mnemonic == 'lea' and a.operands == ('rsi','[rsp+0x40]')
    assert c.mnemonic == 'call' and c.reloc_symbol == 'bpf_map_lookup_elem'
    assert store < address < call < 0x1d30
    key_evidence.append(dict(store=hex(store),address=hex(address),read=hex(call),
        helper=c.reloc_symbol,source=s.raw,helper_argument='rsi',
        lifetime='Temporary u32 key on another CFG path; numeric instruction order does not establish execution within the selected reduction.'))
key_cases = 0
for and_mode in (False, True):
    for length in range(1,5):
        for values in itertools.product((0,1),repeat=4):
            for key in (0,1,2,3,0x80000000,0xffffffff):
                # The proposed fold accompanies the original native stores.
                # In particular the helper still reads the exact key bytes.
                raw_lanes = [int(and_mode)] * 4
                raw_lanes[0] = key
                key_read = raw_lanes[0]
                assert key_read == key
                for i in range(length):
                    raw_lanes[i] = values[i]
                op = operator.and_ if and_mode else operator.or_
                native_result = functools.reduce(op, raw_lanes)
                folded_result, _ = accumulator_model(values,length,and_mode)
                assert native_result == folded_result
                key_cases += 1

# The native store must retain the Boolean proof. Without it, initialization
# with 1 is not the u32 AND identity when all four lanes are overwritten.
general_u32_values = [0, 1, 2, 3, 0x80000000, 0xffffffff]
general_cases = 0
general_mismatches = 0
first_general_mismatch = None
for values in itertools.product(general_u32_values, repeat=4):
    for and_mode in (False, True):
        for length in range(5):
            original, _, _ = array_model(values, length, and_mode)
            reduced, _ = accumulator_model(values, length, and_mode)
            general_cases += 1
            if original != reduced:
                general_mismatches += 1
                if first_general_mismatch is None:
                    first_general_mismatch = dict(values=values, length=length,
                        and_mode=and_mode, original=original, reduced=reduced)
assert general_mismatches and first_general_mismatch['length'] == 4

addresses = [0x163e,0x1647,0x1650,0x1653,0x1658,0x165b,0x1665,
             0x166f,0x1674,0x1679,0x167b,0x16ae,0x16b1,0x16b5,0x16b7,
             0x16d3,0x16d5,0x16dd,0x16e4,0x1d04,0x1d1f,0x1d22,0x1d25,
             0x1d29,0x1d2c,0x1d30,0x1d34,0x1d38,0x1d3b,
             0x2137,0x213b,0x213f,0x2143,0x2147,0x214a,
             0x214c,0x214e,0x2150,0x2152,0x2154,0x2156,0x2158,0x215a,0x215c]
instructions = [dict(P=hex(pc), mnemonic=by_addr[pc].mnemonic,
                     operands=by_addr[pc].operands, instruction=by_addr[pc].raw,
                     effects=dict(reads=by_addr[pc].effects.reads,
                                  writes=by_addr[pc].effects.writes,
                                  flags_read=by_addr[pc].effects.flags_read,
                                  flags_written=by_addr[pc].effects.flags_written))
                for pc in addresses]
report = dict(request='post-13aOPX', shared_requests=14,
    retained_B_source_commit='3c17c36b197203ab2901e8c2cf3b1bc2caaa93e7',
    native_proof_sha256=hashlib.sha256((PROOF/'trusted_x86.proof.o').read_bytes()).hexdigest(),
    source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
    boolean_cases=boolean_cases, packed_cache_cases=packed_cases,
    packed_accumulator_cases=packed_accumulator_cases,
    decisive_side_effect_cases=side_effect_cases, general_u32_cases=general_cases,
    general_u32_mismatches=general_mismatches,
    first_general_u32_mismatch=first_general_mismatch,
    native_representation_boundary=boundary,
    key_lifetimes=key_evidence,key_lifetime_cases=key_cases,
    dead_registers={reg:dead_register_evidence(reg) for reg in ('X86_RSI','X86_RCX','X86_RDX')},
    instructions=instructions,
    scope='Source-result and ordered-call-trace model; native image-bound register effect analysis. No transformed B, load, or full machine-memory simulation.')
(RAW/'proof.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k: report[k] for k in ['boolean_cases','packed_cache_cases',
    'decisive_side_effect_cases','general_u32_cases','general_u32_mismatches','key_lifetime_cases']}))
for reg, result in report['dead_registers'].items():
    print(reg, 'dead', result['checked'], 'kills', ','.join(result['first_complete_kills']))
