"""Collect native stack extents and finite return sites for specialization.

This is a read/write-effect analysis, not another ISA value interpreter. Native
instruction values/flags remain implemented by the C simulator and its contracts.
"""
from collections import deque
from dataclasses import dataclass, field
from helper_abi import HELPER_COPY_SOURCES, HELPER_FULL_WRITES, helper_idents, helper_prototypes
FULL = (1 << 64) - 1
CF, ZF, SF, OF, PF, AF = (1, 2, 4, 8, 16, 32)
ALL_FLAGS = CF | ZF | SF | OF | PF | AF
CC_FLAGS = {'A': CF | ZF, 'AE': CF, 'B': CF, 'BE': CF | ZF, 'E': ZF, 'NE': ZF, 'G': ZF | SF | OF, 'GE': SF | OF, 'L': SF | OF, 'LE': ZF | SF | OF, 'S': SF, 'NS': SF, 'O': OF, 'NO': OF, 'P': PF, 'NP': PF}
CALLER_SAVED = ('rax', 'rcx', 'rdx', 'rsi', 'rdi', 'r8', 'r9', 'r10', 'r11')

@dataclass(frozen=True)
class ReturnAddress:
    context: tuple[int, ...]
    target: int | None

@dataclass(frozen=True)
class PointerAlternatives:
    offsets: frozenset[int]
    external: bool

@dataclass(frozen=True)
class EntryPointer:
    offset: int

@dataclass
class State:
    defined: tuple[int, ...]
    aliases: tuple[int | bool | frozenset[ReturnAddress] | PointerAlternatives | EntryPointer | None, ...]
    flags: int
    opaque: dict[int, int]
    pointers: dict[int, int | bool | frozenset[ReturnAddress] | PointerAlternatives | EntryPointer | None]
    constants: tuple[int | None, ...]
    tags: tuple[int, ...] = ()
    cell_tags: dict[int, int] = field(default_factory=dict)

# May-hold-tag analysis: per register, the set of simulator tags (bit n = tag
# n of X86_SIM_TAG_*) its value may carry. A 64-bit store whose source can only
# carry the scalar tag needs no ghost stack cell.
TAG_SCALAR, TAG_ABI, TAG_PACKET, TAG_PACKET_END, TAG_STACK, TAG_MAP_VALUE, TAG_CODE = 1, 1 << 1, 1 << 2, 1 << 3, 1 << 4, 1 << 6, 1 << 8
TAG_ALL = (1 << 9) - 1
RMW_OPS = {'and', 'or', 'xor', 'add', 'sub', 'adc', 'sbb', 'shl', 'shr', 'sar', 'rol', 'ror', 'not', 'neg', 'inc', 'dec', 'bts', 'btr', 'btc'}
# What a symbol-relative mov/lea can load: map pointer, map value, helper id or code address (or data).
TAG_SYMBOL = TAG_SCALAR | 1 << 5 | TAG_MAP_VALUE | 1 << 7 | TAG_CODE

class CellTags:
    """Tags that stores may leave in stack cells: per exact offset, and for stores to unknown addresses."""
    def __init__(self, by_offset=None, unknown=TAG_SCALAR):
        self.by_offset = dict(by_offset or {})
        self.unknown = unknown

    def key(self):
        return (tuple(sorted(self.by_offset.items())), self.unknown)

    def add(self, location, tags):
        if type(location) is int:
            self.by_offset[location] = self.by_offset.get(location, TAG_SCALAR) | tags
        elif isinstance(location, PointerAlternatives):
            for offset in location.offsets:
                self.add(offset, tags)
        elif location is not False:
            self.unknown |= tags

    def everything(self):
        result = self.unknown
        for tags in self.by_offset.values():
            result |= tags
        return result

    def read(self, location):
        if location is False:
            return TAG_SCALAR
        if type(location) is int:
            result = self.unknown
            for offset, tags in self.by_offset.items():
                if abs(offset - location) < 8:
                    result |= tags
            return result
        if isinstance(location, PointerAlternatives):
            result = TAG_SCALAR
            for offset in location.offsets:
                result |= self.read(offset)
            return result
        return self.everything()

def check_definedness(insns, targets, exit_addr, decode, return_sites=None, stack_value_offsets=None,
                      return_sites_by_pc=None, incoming_states=None, cfg_edges=None, packet_abi=True, stack_value_reads=None,
                      pure_scalar_probe_offsets=None, scalar_cell_offsets=None, probe_scalar_exclude_offsets=None):
    # The tags a stack cell may hold are a property of the whole program; rerun
    # the dataflow until the tags stored anywhere stop growing.
    stored = CellTags()
    while True:
        grown = CellTags(stored.by_offset, stored.unknown)
        narrow_offsets = set()
        extent = _check_definedness(insns, targets, exit_addr, decode, stored, grown, return_sites,
                                    stack_value_offsets, return_sites_by_pc, incoming_states, cfg_edges, packet_abi, stack_value_reads,
                                    narrow_offsets=narrow_offsets)
        if grown.key() == stored.key():
            if (pure_scalar_probe_offsets is not None or probe_scalar_exclude_offsets is not None) and incoming_states is not None:
                regs_all = (*dict.fromkeys((r[0] for r in decode.REGS.values())), 'X86_XMM0')
                rdi_i = regs_all.index('X86_RDI')
                by_pc = {}
                for k_st, v_st in incoming_states.items():
                    pc_st = k_st[1] if isinstance(k_st, tuple) else k_st
                    by_pc.setdefault(pc_st, []).extend(v_st if isinstance(v_st, (list, set, tuple)) else [v_st])
                narrow_imm = set()
                probe_dsts = set()
                u32_reg_stores = set()
                u32_loads = set()
                rsp_idx = regs_all.index('X86_RSP')
                for idx, ins in enumerate(insns):
                    op_l = ins.mnemonic.lower()
                    if op_l == 'call' and ins.reloc_symbol and ('probe_read' in ins.reloc_symbol or 'copy_from_user' in ins.reloc_symbol):
                        sz = None
                        for k in range(max(0, idx - 8), idx):
                            prev = insns[k]
                            if prev.mnemonic.lower() in ('mov', 'movl', 'movabs') and len(prev.operands) == 2 and ('esi' in prev.operands[0].lower() or 'rsi' in prev.operands[0].lower()) and decode.is_int(prev.operands[1]):
                                sz = decode.parse_int(prev.operands[1])
                        span = sz if (isinstance(sz, int) and 0 < sz <= 256) else 8
                        for st in by_pc.get(ins.addr, ()):
                            a = st.aliases[rdi_i]
                            if type(a) is int:
                                if a % 8 == 0 and 'probe_read' in ins.reloc_symbol:
                                    probe_dsts.add(a)
                                if probe_scalar_exclude_offsets is not None:
                                    for off_w in range(a & ~7, a + span, 8):
                                        probe_scalar_exclude_offsets.add(off_w)
                    elif op_l in {'mov', 'movabs'} and len(ins.operands) == 2 and decode.is_mem(ins.operands[0]) and decode.is_int(ins.operands[1]):
                        w_op = decode.operand_width(ins.operands[0])
                        if w_op < 64:
                            base, ix, _, disp = decode.parse_mem_terms(ins.operands[0])
                            if base == 'X86_RSP' and ix == 'X86_REG_NONE':
                                rsp_i = regs_all.index('X86_RSP')
                                for st in by_pc.get(ins.addr, ()):
                                    a = st.aliases[rsp_i]
                                    if type(a) is int:
                                        narrow_imm.add((a + disp) & ~7)
                                    else:
                                        narrow_imm.add(None)
                            else:
                                base_i = regs_all.index(base) if base in regs_all else None
                                ix_i = regs_all.index(ix) if ix in regs_all else None
                                for st in by_pc.get(ins.addr, ()):
                                    b_stk = (base_i is not None and (st.aliases[base_i] is not False or (st.tags[base_i] & TAG_STACK)))
                                    i_stk = (ix_i is not None and (st.aliases[ix_i] is not False or (st.tags[ix_i] & TAG_STACK)))
                                    if b_stk or i_stk:
                                        narrow_imm.add(None)
                    elif op_l == 'mov' and len(ins.operands) == 2:
                        if decode.is_mem(ins.operands[0]) and not decode.is_int(ins.operands[1]) and decode.operand_width(ins.operands[0]) == 32:
                            base, ix, _, disp = decode.parse_mem_terms(ins.operands[0])
                            if base == 'X86_RSP' and ix == 'X86_REG_NONE':
                                for st in by_pc.get(ins.addr, ()):
                                    a = st.aliases[rsp_idx]
                                    if type(a) is int and (a + disp) % 8 == 0:
                                        u32_reg_stores.add(a + disp)
                        elif decode.is_mem(ins.operands[1]) and decode.operand_width(ins.operands[1]) == 32:
                            base, ix, _, disp = decode.parse_mem_terms(ins.operands[1])
                            if base == 'X86_RSP' and ix == 'X86_REG_NONE':
                                for st in by_pc.get(ins.addr, ()):
                                    a = st.aliases[rsp_idx]
                                    if type(a) is int and (a + disp) % 8 == 0:
                                        u32_loads.add(a + disp)
                if probe_scalar_exclude_offsets is not None:
                    probe_scalar_exclude_offsets -= (u32_reg_stores & u32_loads)
                if pure_scalar_probe_offsets is not None and None not in narrow_imm:
                    for off in probe_dsts:
                        if off not in narrow_imm and stored.read(off) in (0, TAG_SCALAR):
                            pure_scalar_probe_offsets.add(off)
            # Cells whose resolved stores are all scalar and hold no narrow
            # constant: the alternative layout keeps them in private stack
            # storage. Storage placement does not change B's values; the
            # checker decides whether it still proves B.
            if scalar_cell_offsets is not None:
                # Keep 64-bit scalar spills whose reload feeds a memory index
                # operand [base + reg*scale + disp] so their verifier range
                # survives across the stack spill.
                index_scalar_offs = set()
                if incoming_states is not None:
                    regs_idx = (*dict.fromkeys((r[0] for r in decode.REGS.values())), 'X86_XMM0')
                    rsp_idx = regs_idx.index('X86_RSP')
                    by_pc_st = {}
                    for (_, pc_k), st_k in incoming_states.items():
                        by_pc_st.setdefault(pc_k, []).append(st_k)
                    for i_pos, ins_k in enumerate(insns):
                        if ins_k.mnemonic == 'mov' and len(ins_k.operands) == 2 and decode.is_mem(ins_k.operands[1]):
                            d_r = decode.reg_info(ins_k.operands[0])
                            if not d_r or d_r[1] != 64:
                                continue
                            mb, mix, _, mdisp = decode.parse_mem_terms(ins_k.operands[1])
                            if mb != 'X86_RSP' or mix != 'X86_REG_NONE':
                                continue
                            load_offs = {st_k.aliases[rsp_idx] + mdisp for st_k in by_pc_st.get(ins_k.addr, ())
                                         if type(st_k.aliases[rsp_idx]) is int and (st_k.aliases[rsp_idx] + mdisp) % 8 == 0}
                            if not load_offs:
                                continue
                            tracked = {d_r[0]}
                            used_as_idx = False
                            for nxt in insns[i_pos + 1:i_pos + 14]:
                                if nxt.mnemonic in {'call', 'ret', 'jmp'} or nxt.mnemonic.startswith('j'):
                                    break
                                for mop in nxt.operands:
                                    if decode.is_mem(mop):
                                        nb, nix, _, _ = decode.parse_mem_terms(mop)
                                        if nix in tracked or (nb in tracked and nix != 'X86_REG_NONE'):
                                            used_as_idx = True
                                            break
                                if used_as_idx:
                                    break
                                if nxt.mnemonic == 'mov' and len(nxt.operands) == 2:
                                    nd = decode.reg_info(nxt.operands[0])
                                    ns = decode.reg_info(nxt.operands[1]) if not decode.is_mem(nxt.operands[1]) else None
                                    if nd and ns and ns[0] in tracked:
                                        tracked.add(nd[0])
                                    elif nd and nd[0] in tracked:
                                        tracked.discard(nd[0])
                                        if not tracked:
                                            break
                                elif nxt.mnemonic in {'shl', 'and', 'lea'} and len(nxt.operands) >= 2:
                                    nd = decode.reg_info(nxt.operands[0])
                                    if nd and nd[0] in tracked and nxt.mnemonic == 'lea':
                                        tracked.discard(nd[0])
                                        if not tracked:
                                            break
                            if used_as_idx:
                                index_scalar_offs.update(load_offs)
                cand_offs = set(stored.by_offset) | {o for o in (stack_value_offsets or ()) if type(o) is int}
                for off in cand_offs:
                    if type(off) is not int or off % 8 != 0 or off in index_scalar_offs:
                        continue
                    exact = 0
                    for other, tags in stored.by_offset.items():
                        if type(other) is int and abs(other - off) < 8:
                            exact |= tags
                    if exact in (0, TAG_SCALAR) and (
                            off not in narrow_offsets or exact == 0 or
                            (probe_scalar_exclude_offsets is not None and off in probe_scalar_exclude_offsets)):
                        scalar_cell_offsets.add(off)
            return extent
        stored = grown

def _check_definedness(insns, targets, exit_addr, decode, stored_tags, stored_out, return_sites, stack_value_offsets,
                       return_sites_by_pc, incoming_states, cfg_edges, packet_abi, stack_value_reads,
                       narrow_offsets=None):
    regs = (*dict.fromkeys((r[0] for r in decode.REGS.values())), 'X86_XMM0')
    index = {reg: i for i, reg in enumerate(regs)}

    def ri(operand):
        if operand.lower() == 'xmm0':
            return (index['X86_XMM0'], 128, 0)
        parsed = decode.reg_info(operand)
        return (index[parsed[0]], parsed[1], parsed[2]) if parsed else None
    rsp, rax = (ri('rsp')[0], ri('rax')[0])
    by_addr = {i.addr: i for i in insns}
    following = {a.addr: b.addr for a, b in zip(insns, insns[1:])}
    defined = [0] * len(regs)
    aliases = [None] * len(regs)
    defined[ri('rdi')[0]] = defined[rsp] = FULL
    aliases[ri('rdi')[0]], aliases[rsp] = (False if packet_abi else EntryPointer(0), 0)
    outer_return = frozenset({ReturnAddress((), None)})
    # X86_SIM_L_DECLARE_REG starts every register as an unspecified scalar; the
    # entry sets the ABI tag on rdi and rsp addresses the private stack.
    tags0 = [TAG_SCALAR] * len(regs)
    tags0[ri('rdi')[0]], tags0[rsp] = (TAG_ABI, TAG_STACK | TAG_SCALAR)
    initial = State(tuple(defined), tuple(aliases), 0, {}, {0: outer_return}, (None,) * len(regs), tuple(tags0))
    states = {((), insns[0].addr): initial}
    queue = deque(states)
    lowest_stack = 0
    caller_saved_regs = {ri(r)[0] for r in CALLER_SAVED} | {index['X86_XMM0']}

    def same(a, b):
        return type(a) is type(b) and a == b

    def joined_pointer(a, b, widen=False):
        if isinstance(a, frozenset) and isinstance(b, frozenset):
            return a | b
        if same(a, b):
            return a
        if a is None or b is None:
            return None

        def alternatives(value):
            if isinstance(value, PointerAlternatives):
                return value
            if type(value) is int:
                return PointerAlternatives(frozenset({value}), False)
            if value is False or isinstance(value, EntryPointer):
                return PointerAlternatives(frozenset(), True)
            return None
        left, right = (alternatives(a), alternatives(b))
        if left is not None and right is not None:
            # A loop increment can enumerate offsets forever (including the
            # linker's local memcpy/memset loops). Forget the growing exact
            # pointer set at a backedge using the existing unknown element.
            # Concrete return-address sets retain their separate finite join.
            if widen and not right.offsets <= left.offsets:
                return None
            return PointerAlternatives(left.offsets | right.offsets, left.external or right.external)
        return None

    def offset_pointer(value, displacement):
        def shifted(offset):
            return ((offset + displacement + (1 << 63)) & FULL) - (1 << 63)
        if isinstance(value, EntryPointer):
            return EntryPointer(shifted(value.offset))
        if type(value) is int:
            return shifted(value)
        if isinstance(value, PointerAlternatives):
            return PointerAlternatives(frozenset(shifted(offset) for offset in value.offsets), value.external)
        if isinstance(value, frozenset) and displacement:
            # Return-PC facts describe exact continuations, not a pointer
            # range. A displaced LEA cannot retain the original RET edge.
            return None
        return value

    def joined(a, b, widen=False):
        opaque = {p: a.opaque.get(p, 255) & b.opaque.get(p, 255) for p in a.opaque.keys() | b.opaque.keys()}
        opaque = {p: v for p, v in opaque.items() if v != 255}
        pointers = {p: joined_pointer(a.pointers.get(p, False), b.pointers.get(p, False), widen) for p in a.pointers.keys() | b.pointers.keys()}
        return State(tuple((x & y for x, y in zip(a.defined, b.defined))), tuple((joined_pointer(x, y, widen) for x, y in zip(a.aliases, b.aliases))), a.flags & b.flags, opaque, pointers, tuple((x if x == y else None for x, y in zip(a.constants, b.constants))), tuple((x | y for x, y in zip(a.tags, b.tags))),
                     {p: a.cell_tags[p] | b.cell_tags[p] for p in a.cell_tags.keys() & b.cell_tags.keys()})

    def push(context, addr, state, backedge=False):
        nonlocal lowest_stack
        if cfg_edges is not None:
            cfg_edges.add((current_pc, addr))
        if type(state.aliases[rsp]) is int:
            lowest_stack = min(lowest_stack, state.aliases[rsp])
        if addr == exit_addr:
            return
        if addr not in by_addr:
            raise ValueError(f'ABI CFG target 0x{addr:x} is not an instruction')
        key = (context, addr)
        old = states.get(key)
        merged = state if old is None else joined(old, state, backedge)
        if old != merged:
            states[key] = merged
            queue.append(key)

    def mask(state, operand):
        parsed = ri(operand)
        if parsed is None:
            return FULL
        reg, width, shift = parsed
        return state.defined[reg] >> shift & (1 << width) - 1
    def remember_stack_read(location):
        if stack_value_reads is None or location is False or isinstance(location, EntryPointer):
            return
        if isinstance(location, PointerAlternatives):
            stack_value_reads.update(location.offsets)
        else:
            stack_value_reads.add(location)

    def return_from(state):
        stack = state.aliases[rsp]
        remember_stack_read(stack)
        # False marks an external pointer; Python otherwise aliases it with
        # private stack offset zero when looking up the saved return value.
        destinations = state.pointers.get(stack) if type(stack) is int else None
        if return_sites_by_pc is not None:
            if (not isinstance(destinations, frozenset) or not destinations or
                    any(d.target is None for d in destinations)):
                return_sites_by_pc[addr] = None
            elif return_sites_by_pc.get(addr, set()) is not None:
                return_sites_by_pc.setdefault(addr, set()).update(d.target for d in destinations)
        for destination in destinations if isinstance(destinations, frozenset) else ():
            if destination.target is not None:
                if return_sites is not None:
                    return_sites.add(destination.target)
                returned_alias = list(state.aliases)
                returned_alias[rsp] += 8
                push(destination.context, destination.target, State(
                    state.defined, tuple(returned_alias), state.flags,
                    state.opaque, state.pointers, state.constants, state.tags, state.cell_tags))

    while queue:
        context, addr = queue.popleft()
        current_pc = addr
        incoming = states[context, addr]
        insn = by_addr[addr]
        op, args = (insn.mnemonic, insn.operands)
        where = f'0x{addr:x}: {insn.raw}'
        bits, alias = (list(incoming.defined), list(incoming.aliases))
        opaque, pointers = (dict(incoming.opaque), dict(incoming.pointers))
        cell_tags = dict(incoming.cell_tags)
        flags = incoming.flags
        constants = list(incoming.constants)
        tg = list(incoming.tags)
        mem_location = {}

        def tag_of(operand):
            parsed = ri(operand)
            return incoming.tags[parsed[0]] if parsed else TAG_SCALAR

        def loaded_tags(operand):
            if insn.reloc_symbol is not None:
                return TAG_ALL
            base, ix, _, _ = decode.parse_mem_terms(operand)
            base_tags = (incoming.tags[index[base]] if base != 'X86_REG_NONE' else TAG_SCALAR) | (
                incoming.tags[index[ix]] if ix != 'X86_REG_NONE' else TAG_SCALAR)
            result = TAG_SCALAR
            if base_tags & TAG_STACK:
                location = mem_location.get(operand)
                # An exact reaching full-width stack store supplies the tag,
                # including a pointer tag, without an extra scalar alternative.
                if type(location) is int and location in incoming.cell_tags:
                    return incoming.cell_tags[location]
                result |= stored_tags.read(location)
            # Only XDP and skb contexts hand out packet pointers; a raw context loads scalars.
            if base_tags & TAG_ABI and packet_abi:
                result |= TAG_PACKET | TAG_PACKET_END
            return result

        def shift_count(operand, width):
            if decode.is_int(operand):
                value = decode.parse_int(operand)
            else:
                reg = ri(operand)
                value = incoming.constants[reg[0]] if reg else None
                if value is not None:
                    value >>= reg[2]
            return None if value is None else value & (63 if width == 64 else 31)
        no_pointer = object()

        def write(operand, value=None, pointer=no_pointer, constant=None):
            parsed = ri(operand)
            if parsed is None:
                return
            reg, width, shift = parsed
            tg[reg] = TAG_ALL
            if value is None:
                value = (1 << width) - 1
            lane = (1 << width) - 1 << shift
            bits[reg] = bits[reg] & ~lane | value << shift & lane
            if width == 32:
                bits[reg] |= FULL ^ 4294967295
            if pointer is no_pointer:
                pointer = None if isinstance(incoming.aliases[reg], PointerAlternatives) and constant is None else False
            alias[reg] = pointer if width == 64 else None if isinstance(incoming.aliases[reg], PointerAlternatives) else False
            if constant is not None:
                constant = constant << shift & lane
                constants[reg] = constant if width in {32, 64, 128} else constants[reg] & ~lane | constant if constants[reg] is not None else None
            else:
                constants[reg] = None

        def address(operand):
            base, ix, scale, disp = decode.parse_mem_terms(operand)
            if disp >= 1 << 63:
                disp -= 1 << 64
            if ix != 'X86_REG_NONE':
                iv = incoming.constants[index[ix]]
                if base != 'X86_REG_NONE' and (type(alias[index[base]]) is int or isinstance(alias[index[base]], (PointerAlternatives, EntryPointer))):
                    return offset_pointer(alias[index[base]], (iv << scale) + disp) if iv is not None else None
                if incoming.aliases[index[ix]] is not False:
                    return None
                return False if base == 'X86_REG_NONE' or alias[index[base]] is False else None
            if base == 'X86_REG_NONE':
                return False
            origin = alias[index[base]]
            return offset_pointer(origin, disp)

        def read_alias(location, width):
            remember_stack_read(location)
            if type(location) is int:
                value = sum((opaque.get(location + j, 255) << 8 * j for j in range(width // 8)))
                return (value, pointers.get(location, False) if width == 64 else False)
            if isinstance(location, PointerAlternatives):
                choices = [read_alias(offset, width) for offset in location.offsets]
                if location.external:
                    choices.append(((1 << width) - 1, False))
                if not choices:
                    return (0, None)
                value, pointer = choices[0]
                for bits, next_pointer in choices[1:]:
                    value &= bits
                    pointer = joined_pointer(pointer, next_pointer)
                return (value, pointer)
            if location is None:
                return (0, None)
            return ((1 << width) - 1, False)

        def read_memory(operand, width):
            return read_alias(address(operand), width)

        def store(operand, width, value=FULL, pointer=False, src_tags=None):
            nonlocal pointers
            location = address(operand)
            if isinstance(location, EntryPointer):
                location = False
            if src_tags is None:
                # Arithmetic on memory leaves a value; every other store form
                # (xchg, xadd, string moves) may move a tagged value.
                src_tags = TAG_SCALAR if op in RMW_OPS or op.startswith('set') else TAG_ALL
                for arg in args:
                    src_tags |= tag_of(arg) if ri(arg) else TAG_SCALAR
            # Exact full-width spills carry their reaching store's tags. Any
            # overlapping or unresolved write discards that more precise fact.
            if type(location) is int:
                for at in list(cell_tags):
                    if at < location + width // 8 and at + 8 > location:
                        del cell_tags[at]
                if width == 64 and op in {'mov', 'movabs'} and insn.reloc_symbol is None:
                    cell_tags[location] = src_tags
            elif location is not False or any(
                    incoming.tags[index[r]] & TAG_STACK for r in decode.parse_mem_terms(operand)[:2]
                    if r != 'X86_REG_NONE'):
                cell_tags.clear()
            # Only full-width stores can create ghost-cache facts. Track
            # destinations regardless of the source's coarse alias class. A
            # scalar store keeps its verifier range in the cell as well.
            immediate_store = op in {'mov', 'movabs'} and decode.is_int(args[1])
            if width == 64 and not immediate_store:
                stored_out.add(location, src_tags)
            if stack_value_offsets is not None and immediate_store and width < 64:
                # An immediate store of 1, 2 or 4 bytes keeps its constant in the cell.
                if type(location) is int:
                    stack_value_offsets.add(location)
                elif isinstance(location, PointerAlternatives):
                    stack_value_offsets.update(location.offsets)
                if narrow_offsets is not None:
                    if type(location) is int and location % 8 == 0:
                        narrow_offsets.add(location)
                    elif isinstance(location, PointerAlternatives):
                        narrow_offsets.update(o for o in location.offsets if o % 8 == 0)
            if stack_value_offsets is not None and width == 64 and not immediate_store:
                if type(location) is int:
                    stack_value_offsets.add(location)
                elif isinstance(location, PointerAlternatives):
                    stack_value_offsets.update(location.offsets)
                elif location is not False:
                    stack_value_offsets.add(None)
            if isinstance(location, PointerAlternatives):
                full = (1 << width) - 1
                for target in location.offsets:
                    for p in list(pointers):
                        if p < target + width // 8 and p + 8 > target:
                            pointers[p] = None
                    for j in range(width // 8):
                        byte = opaque.get(target + j, 255) & (value >> 8 * j & 255)
                        if byte != 255:
                            opaque[target + j] = byte
                return
            if type(location) is not int:
                if location is None:
                    pointers = {p: v for p, v in pointers.items() if not isinstance(v, EntryPointer)}
                return
            for p in list(pointers):
                if p < location + width // 8 and p + 8 > location:
                    del pointers[p]
            for j in range(width // 8):
                byte = value >> 8 * j & 255
                if byte == 255:
                    opaque.pop(location + j, None)
                else:
                    opaque[location + j] = byte
            if width == 64:
                pointers[location] = pointer
        for arg in args:
            if decode.is_mem(arg) and op not in {'lea', 'nop', 'data16', 'cs'}:
                mem_location[arg] = address(arg)
        if insn.map_table is not None:
            write(args[0], FULL, pointer=False)
        elif op in {'mov', 'movabs', 'movzx', 'movsx', 'movsxd', 'movaps', 'movups', 'movbe'}:
            dst = ri(args[0])
            src = ri(args[1])
            if dst:
                width = dst[1]
                if src:
                    value, pointer = (mask(incoming, args[1]), incoming.aliases[src[0]])
                    if op in {'movsx', 'movsxd'} and (not value & 1 << src[1] - 1):
                        value &= (1 << src[1]) - 1
                    else:
                        value |= FULL ^ (1 << (src[1] if src else width)) - 1
                elif decode.is_mem(args[1]) and insn.reloc_symbol is None:
                    mw = decode.operand_width(args[1], 32 if op == 'movsxd' else width)
                    value, pointer = read_memory(args[1], mw)
                    if op not in {'movsx', 'movsxd'} or value & 1 << mw - 1:
                        value |= FULL ^ (1 << mw) - 1
                else:
                    value, pointer = (FULL, False)
                if op == 'movbe':
                    value = int.from_bytes((value & (1 << width) - 1).to_bytes((width + 7) // 8, 'little'), 'big')
                constant = None
                if src and incoming.constants[src[0]] is not None:
                    constant = incoming.constants[src[0]] >> src[2] & (1 << src[1]) - 1
                    if op in {'movsx', 'movsxd'} and constant & 1 << (src[1] - 1):
                        constant -= 1 << src[1]
                elif decode.is_int(args[1]) and insn.reloc_symbol is None:
                    constant = decode.parse_int(args[1])
                if isinstance(pointer, EntryPointer) and (op not in {'mov', 'movabs'} or (src and src[1:] != (64, 0))):
                    pointer = False
                write(args[0], value, pointer, constant)
            elif decode.is_mem(args[0]):
                width = decode.operand_width(args[0], src[1] if src else 64)
                value = mask(incoming, args[1])
                if op == 'movbe':
                    value = int.from_bytes((value & (1 << width) - 1).to_bytes(width // 8, 'little'), 'big')
                store(args[0], width, value, incoming.aliases[src[0]] if src and op != 'movbe' else False,
                      tag_of(args[1]) if op != 'movbe' else TAG_SCALAR)
        elif op == 'lea':
            location = address(args[1])
            write(args[0], FULL, location)
        elif op == 'push':
            cell_tags.clear()
            width = insn.stack_width or (ri(args[0])[1] if ri(args[0]) else decode.operand_width(args[0]))
            size = 2 if width == 16 else 8
            value, pointer = read_memory(args[0], width) if decode.is_mem(args[0]) else (mask(incoming, args[0]), incoming.aliases[ri(args[0])[0]] if ri(args[0]) else False)
            offset = alias[rsp]
            alias[rsp] = offset - size if type(offset) is int else None
            at = alias[rsp] if type(alias[rsp]) is int else 0
            if type(alias[rsp]) is not int:
                pointers = {p: v for p, v in pointers.items() if not isinstance(v, EntryPointer)}
                pointer = False
            for j in range(size):
                byte = value >> 8 * j & 255
                if byte != 255:
                    opaque[at + j] = byte
                else:
                    opaque.pop(at + j, None)
            for p in list(pointers):
                if isinstance(pointers[p], EntryPointer) and p < at + size and p + 8 > at:
                    del pointers[p]
            pointers[at] = pointer if size == 8 else False
            if stack_value_offsets is not None and size == 8:
                stack_value_offsets.add(at if type(alias[rsp]) is int else None)
            stored_out.add(at if type(alias[rsp]) is int else None, loaded_tags(args[0]) if decode.is_mem(args[0]) else tag_of(args[0]))
        elif op == 'pop':
            cell_tags.clear()
            remember_stack_read(alias[rsp])
            width = insn.stack_width or (ri(args[0])[1] if ri(args[0]) else decode.operand_width(args[0]))
            size = 2 if width == 16 else 8
            offset = alias[rsp]
            value = sum((opaque.get(offset + j, 255) << 8 * j for j in range(size))) if type(offset) is int else 0
            pointer = pointers.get(offset, False) if type(offset) is int and size == 8 else False
            alias[rsp] = offset + size if type(offset) is int else None
            if ri(args[0]):
                write(args[0], value, pointer)
            else:
                store(args[0], width, value, pointer)
        elif op.startswith('cmov'):
            if ri(args[1]):
                pointer = joined_pointer(alias[ri(args[0])[0]], alias[ri(args[1])[0]])
                write(args[0], FULL, pointer)
            else:
                value, pointer = read_memory(args[1], decode.operand_width(args[1], ri(args[0])[1]))
                pointer = joined_pointer(incoming.aliases[ri(args[0])[0]], pointer)
                write(args[0], value & mask(incoming, args[0]), pointer)
        elif op.startswith('set') and op in decode.CC_AUX:
            if ri(args[0]):
                write(args[0])
            else:
                store(args[0], 8)
        elif op == 'xchg':
            width = ri(args[0])[1] if ri(args[0]) else decode.operand_width(args[0])
            values = [read_memory(arg, width) if decode.is_mem(arg) else (mask(incoming, arg), incoming.aliases[ri(arg)[0]]) for arg in args]
            for arg, (value, pointer) in zip(args, reversed(values)):
                if ri(arg):
                    write(arg, value, pointer)
                else:
                    store(arg, width, value, pointer)
        elif op in {'shl', 'shr', 'sar'} and (len(args) == 1 or decode.is_int(args[1])):
            width = ri(args[0])[1] if ri(args[0]) else decode.operand_width(args[0])
            value = mask(incoming, args[0]) if ri(args[0]) else read_memory(args[0], width)[0]
            count = (decode.parse_int(args[1]) if len(args) > 1 else 1) & (63 if width == 64 else 31)
            full = (1 << width) - 1
            if count:
                if op == 'shl':
                    result = (value << count | (1 << count) - 1) & full
                else:
                    fill = full ^ (1 << max(0, width - count)) - 1
                    result = value >> count
                    if op == 'shr' or value & 1 << width - 1:
                        result |= fill
                flags = (SF if result & 1 << width - 1 else 0) | (ZF if result == full else 0)
                if result & 255 == 255:
                    flags |= PF
                bit = width - count if op == 'shl' else min(count - 1, width - 1)
                if (count < width or op == 'sar') and value & 1 << bit:
                    flags |= CF
                if count == 1 and (op == 'sar' or value & 1 << width - 1):
                    if op != 'shl' or flags & CF:
                        flags |= OF
            else:
                result = value
            if ri(args[0]):
                write(args[0], result)
            else:
                store(args[0], width, result)
        elif op in {'shld', 'shrd'} and ri(args[0]) and (ri(args[0])[1] == 16) and (shift_count(args[-1], 16) is None or shift_count(args[-1], 16) > 16):
            write(args[0], 0)
            flags = 0
        elif op in {'and', 'or', 'xor', 'test'}:
            width = ri(args[0])[1] if ri(args[0]) else decode.operand_width(args[0])
            full = (1 << width) - 1
            operands = []
            for arg in args:
                if decode.is_mem(arg):
                    operands.append((read_memory(arg, width)[0], None))
                elif ri(arg):
                    reg, rw, shift = ri(arg)
                    constant = incoming.constants[reg]
                    operands.append((mask(incoming, arg), None if constant is None else constant >> shift & (1 << rw) - 1))
                else:
                    constant = decode.parse_int(arg) & (1 << min(width, 32)) - 1
                    if width == 64 and constant & 1 << 31:
                        constant |= FULL ^ 4294967295
                    operands.append((full, constant))
            known = operands[0][0] & operands[1][0] & full
            zero = op == 'xor' and args[0] == args[1] and ri(args[0])
            if zero:
                known = full
            for _, constant in operands:
                if constant is not None:
                    if op in {'and', 'test'}:
                        known |= ~constant & full
                    elif op == 'or':
                        known |= constant & full
            flags = CF | OF | (SF if known & 1 << width - 1 else 0)
            if known == full:
                flags |= ZF
            if known & 255 == 255:
                flags |= PF
            if op != 'test':
                constant = 0 if zero else None
                left, right = (operands[0][1], operands[1][1])
                if left is not None and right is not None:
                    constant = left & right if op == 'and' else left | right if op == 'or' else left ^ right
                elif op == 'and' and (left == 0 or right == 0):
                    constant = 0
                elif op == 'or' and (left == full or right == full):
                    constant = full
                if ri(args[0]):
                    write(args[0], known, constant=constant)
                else:
                    store(args[0], width, known)
        elif op in {'inc', 'dec', 'neg', 'not'}:
            width = ri(args[0])[1] if ri(args[0]) else decode.operand_width(args[0])
            full = (1 << width) - 1
            known = mask(incoming, args[0]) if ri(args[0]) else read_memory(args[0], width)[0]
            result = known
            if op != 'not':
                unknown = full ^ known
                result = full if not unknown else (unknown & -unknown) - 1
                flags = ZF | SF | OF if result == full else 0
                if result & 255 == 255:
                    flags |= PF
                if result & 15 == 15:
                    flags |= AF
                flags |= incoming.flags & CF if op in {'inc', 'dec'} else CF if result == full else 0
            if ri(args[0]):
                reg, width, shift = ri(args[0])
                old = incoming.constants[reg]
                constant = None if old is None else old >> shift & full
                if constant is not None:
                    constant = (constant + 1 if op == 'inc' else constant - 1 if op == 'dec' else -constant if op == 'neg' else ~constant) & full
                write(args[0], result, constant=constant)
                if width == 64 and type(incoming.aliases[reg]) is int and (op in {'inc', 'dec'}):
                    alias[reg] = incoming.aliases[reg] + (1 if op == 'inc' else -1)
                elif width == 64 and incoming.aliases[reg] is None and op in {'inc', 'dec'}:
                    alias[reg] = None
            else:
                store(args[0], width, result)
        elif op in {'add', 'sub', 'adc', 'sbb', 'cmp'}:
            width = ri(args[0])[1] if ri(args[0]) else decode.operand_width(args[0])
            full = (1 << width) - 1
            values = [read_memory(arg, width)[0] if decode.is_mem(arg) else mask(incoming, arg) for arg in args]
            zero = op in {'sub', 'cmp'} and args[0] == args[1] and ri(args[0])
            known = full if zero else values[0] & values[1] & full
            unknown = full ^ known
            result = full if not unknown else (unknown & -unknown) - 1
            flags = CF | ZF | SF | OF if result == full else 0
            if result & 255 == 255:
                flags |= PF
            if result & 15 == 15:
                flags |= AF
            if op != 'cmp':
                old = alias[ri(args[0])[0]] if ri(args[0]) else False
                if ri(args[0]):
                    write(args[0], result, constant=0 if zero else None)
                else:
                    store(args[0], width, result)
                if width == 64 and (type(old) is int or isinstance(old, (PointerAlternatives, EntryPointer))) and decode.is_int(args[1]):
                    delta = decode.parse_int(args[1])
                    if delta >= 1 << 63:
                        delta -= 1 << 64
                    if op in {'add', 'sub'}:
                        alias[ri(args[0])[0]] = offset_pointer(old, delta if op == 'add' else -delta)
                    elif op in {'adc', 'sbb'}:
                        alias[ri(args[0])[0]] = None
                elif width == 64 and ri(args[0]) and op in {'add', 'sub', 'adc', 'sbb'} and not zero:
                    source = incoming.aliases[ri(args[1])[0]] if ri(args[1]) else False
                    if old is not False or (op in {'add', 'adc'} and source is not False):
                        alias[ri(args[0])[0]] = None
        elif op not in {'call', 'ret', 'jmp', 'nop', 'data16', 'cs'} and (not op.startswith('j')):
            zero = op in {'pxor', 'xorps'} and len(args) == 2 and (args[0] == args[1]) and ri(args[0])
            pure = op in {'andn', 'bzhi', 'mulx', 'popcnt', 'movbe', 'shlx', 'shrx', 'sarx', 'rorx'} or (op == 'imul' and len(args) == 3)
            for n, arg in enumerate(args):
                if ri(arg) and (not zero) and (not (n == 0 and pure or (op == 'mulx' and n == 1))):
                    if n == 2 and op in {'bzhi', 'shlx', 'shrx', 'sarx'}:
                        required = 255 if op == 'bzhi' else 63 if ri(args[0])[1] == 64 else 31
                if decode.is_mem(arg):
                    value, _ = read_memory(arg, decode.operand_width(arg))
            if op == 'div' and len(args) == 1:
                width = ri(args[0])[1] if ri(args[0]) else decode.operand_width(args[0])
                low, high = {8: ('ax', None), 16: ('ax', 'dx'), 32: ('eax', 'edx'), 64: ('rax', 'rdx')}[width]
                write('ax' if width == 8 else low)
                if high is not None:
                    write(high)
            elif op in {'mul', 'imul', 'idiv'} and len(args) == 1:
                write('rax')
                write('rdx')
            elif op in {'cbw', 'cwde', 'cdqe'}:
                source, target = {'cbw': ('al', 'ax'), 'cwde': ('ax', 'eax'), 'cdqe': ('eax', 'rax')}[op]
                source_bits, target_bits = (ri(source)[1], ri(target)[1])
                known = mask(incoming, source)
                if known & 1 << source_bits - 1:
                    known |= (1 << target_bits) - 1 ^ (1 << source_bits) - 1
                constant = incoming.constants[ri(source)[0]]
                if constant is not None:
                    constant &= (1 << source_bits) - 1
                    if constant & 1 << source_bits - 1:
                        constant -= 1 << source_bits
                    constant &= (1 << target_bits) - 1
                write(target, known, constant=constant)
            elif op in {'cdq', 'cqo', 'cwd'}:
                source, target = {'cwd': ('ax', 'dx'), 'cdq': ('eax', 'edx'), 'cqo': ('rax', 'rdx')}[op]
                known = (1 << ri(target)[1]) - 1 if mask(incoming, source) & 1 << ri(source)[1] - 1 else 0
                write(target, known)
            elif op == 'mulx':
                write(args[0])
                write(args[1])
            elif op == 'xadd':
                for arg in args:
                    if ri(arg):
                        write(arg)
            elif args and ri(args[0]) and (op != 'bt'):
                write(args[0], constant=0 if zero else None)
            if args and decode.is_mem(args[0]) and (op != 'bt'):
                store(args[0], decode.operand_width(args[0]))
            if op in {'xadd', 'popcnt'}:
                flags = ALL_FLAGS
            elif op in {'bzhi', 'andn'}:
                flags = CF | ZF | SF | OF
            elif op in {'mul', 'imul'}:
                flags = CF | OF
            elif op in {'div', 'idiv'}:
                flags = 0
            elif op == 'bt':
                flags = flags & ZF | CF
            elif op in {'shl', 'shr', 'sar', 'shld', 'shrd', 'rol', 'ror'}:
                width = ri(args[0])[1] if ri(args[0]) else decode.operand_width(args[0])
                count = shift_count(args[-1], width)
                if count != 0:
                    new = CF | (OF if count == 1 else 0)
                    if op not in {'rol', 'ror'}:
                        new |= ZF | SF | PF
                    else:
                        new |= flags & (ZF | SF | PF | AF)
                    flags = flags & new if count is None else new
        if op in {'shl','shr','sar','shld','shrd','rol','ror'}:
            width = ri(args[0])[1] if ri(args[0]) else decode.operand_width(args[0])
            count = 1 if len(args) == 1 else shift_count(args[-1], width)
            if width == 64 and (count is None or count == 0):
                if ri(args[0]):
                    reg = ri(args[0])[0]
                    alias[reg] = incoming.aliases[reg] if count == 0 or incoming.aliases[reg] is False else None
                elif stack_value_offsets is not None:
                    stack_value_offsets.add(None)
        # RSP is a private-stack offset even when its concrete value is
        # unknown; it must never justify dropping cache destinations.
        if stack_value_offsets is not None and type(alias[rsp]) is not int:
            stack_value_offsets.add(None)
        # Tags of the register an instruction wrote. write() set every written
        # register to any-tag; the forms below have exact tag rules in the
        # simulator (a 32/64-bit value write stores the scalar tag, 8/16-bit
        # writes keep the old tag, pointer arithmetic and copies keep the tag).
        dst = ri(args[0]) if args else None
        if dst is not None and not insn.map_table and insn.reloc_symbol is not None and \
                op in {'mov', 'movabs', 'lea'} and len(args) == 2:
            tg[dst[0]] = TAG_SYMBOL if dst[1] == 64 else TAG_SCALAR if dst[1] == 32 else incoming.tags[dst[0]] | TAG_SCALAR
        elif dst is not None and not insn.map_table and insn.reloc_symbol is None:
            old = incoming.tags[dst[0]]
            if op in {'mov', 'movabs', 'movzx', 'movsx', 'movsxd'} and len(args) == 2:
                src = ri(args[1])
                copy = op in {'mov', 'movabs'} and dst[1] == 64
                if decode.is_int(args[1]):
                    new = TAG_SCALAR
                elif src:
                    new = incoming.tags[src[0]] if copy and src[1] == 64 else TAG_SCALAR
                elif decode.is_mem(args[1]):
                    new = loaded_tags(args[1]) if copy else TAG_SCALAR
                else:
                    new = TAG_ALL
                # xmm0 holds a 128-bit value; moves through it may carry any tag.
                tg[dst[0]] = TAG_ALL if dst[1] == 128 else new if dst[1] >= 32 else old | new
            elif op == 'xor' and len(args) == 2 and args[0] == args[1]:
                tg[dst[0]] = TAG_SCALAR
            elif op in {'and', 'or', 'xor', 'add', 'sub', 'adc', 'sbb', 'shl', 'shr', 'sar', 'inc', 'dec', 'neg', 'not'}:
                if dst[1] == 32:
                    tg[dst[0]] = TAG_SCALAR
                else:
                    new = old
                    for arg in args[1:]:
                        new |= loaded_tags(arg) if decode.is_mem(arg) else tag_of(arg) if ri(arg) else TAG_SCALAR
                    tg[dst[0]] = new
            elif op == 'lea' and len(args) == 2:
                # A 64-bit lea keeps the tag of its base or index register; a
                # narrower one is a scalar value write.
                base, ix, _, _ = decode.parse_mem_terms(args[1])
                new = TAG_SCALAR
                for reg in (base, ix):
                    new |= incoming.tags[index[reg]] if reg != 'X86_REG_NONE' else TAG_SCALAR
                tg[dst[0]] = new if dst[1] == 64 else TAG_SCALAR if dst[1] == 32 else old | TAG_SCALAR
            elif op == 'pop' and len(args) == 1:
                # The popped value is whatever a cell holds.
                width = insn.stack_width or dst[1]
                tg[dst[0]] = (stored_tags.read(incoming.aliases[rsp]) | TAG_SCALAR) if width == 64 else old | TAG_SCALAR
            elif op in {'imul', 'andn', 'popcnt', 'bzhi', 'shlx', 'shrx', 'sarx', 'rorx'}:
                tg[dst[0]] = TAG_SCALAR if dst[1] >= 32 else old | TAG_SCALAR
            elif op.startswith('set') and op in decode.CC_AUX:
                tg[dst[0]] = old | TAG_SCALAR
            elif op.startswith('cmov') and len(args) == 2:
                src = ri(args[1])
                if dst[1] == 64:
                    new = incoming.tags[src[0]] if src else loaded_tags(args[1]) if decode.is_mem(args[1]) else TAG_ALL
                    tg[dst[0]] = old | new
                else:
                    tg[dst[0]] = old | TAG_SCALAR
            elif op in {'rol', 'ror', 'bswap', 'bsf', 'bsr', 'lzcnt', 'tzcnt'}:
                tg[dst[0]] = TAG_SCALAR if dst[1] >= 32 else old | TAG_SCALAR
        state = State(tuple(bits), tuple(alias), flags, opaque, pointers, tuple(constants), tuple(tg), cell_tags)
        next_pc = following.get(addr)
        direct = insn.reloc_target if insn.reloc_target is not None else decode.branch_target(args[0]) if args else None
        if op == 'call' or (op == 'jmp' and decode.is_helper_symbol(insn.reloc_symbol)):
            if insn.kernel_function is not None:
                function = insn.kernel_function
                for arg, reg in zip(function.get('arguments', []), ('rdi', 'rsi', 'rdx', 'rcx', 'r8', 'r9')):
                    if not arg['pointer']:
                        continue
                    start = state.aliases[ri(reg)[0]]
                    if type(start) is int or start is None or isinstance(start, PointerAlternatives) or state.tags[ri(reg)[0]] & TAG_STACK:
                        pointers = {}
                        cell_tags.clear()
                for reg in CALLER_SAVED:
                    bits[ri(reg)[0]] = 0; alias[ri(reg)[0]] = None; constants[ri(reg)[0]] = None
                result = function.get('result')
                if result and result['type'] != 'void':
                    bits[rax] = FULL if result['size'] >= 4 else (1 << (result['size'] * 8)) - 1
                    alias[rax] = False
                bits[index['X86_XMM0']] = 0
                alias[index['X86_XMM0']] = None
                constants[index['X86_XMM0']] = None
                tg = [TAG_ALL if n in caller_saved_regs else t for n, t in enumerate(tg)]
                push(context, next_pc, State(tuple(bits), tuple(alias), 0, opaque, pointers, tuple(constants), tuple(tg), cell_tags))
                continue
            choices = targets.get(addr, ())
            names = [helper_idents()[v] for kind, v in choices if kind == 'scalar']
            if decode.is_helper_symbol(insn.reloc_symbol):
                names.append(insn.reloc_symbol)
            if insn.reloc_symbol in {'memcpy', 'memset'}:
                names.append(insn.reloc_symbol)
            for name in names:
                if name not in {'memcpy', 'memset'}:
                    params = helper_prototypes()[name].arguments
                    for n, param in enumerate([] if params == 'void' else params.split(',')):
                        if param.strip() == '...':
                            break
                        reg = ('rdi', 'rsi', 'rdx', 'rcx', 'r8')[n]
                        if '*' not in param and any((t in param.split() for t in ('__u32', '__s32', 'int'))):
                            reg = {'rdi': 'edi', 'rsi': 'esi', 'rdx': 'edx', 'rcx': 'ecx', 'r8': 'r8d'}[reg]
            if names:
                effects = []
                arg_regs = ('rdi', 'rsi', 'rdx', 'rcx', 'r8')
                for name in names:
                    written, saved = (dict(state.opaque), dict(state.pointers))
                    copy_precise = False
                    effect = HELPER_FULL_WRITES.get(name)
                    if effect is not None:
                        dst, size = (ri(arg_regs[n])[0] for n in effect)
                        start, length = (incoming.aliases[dst], incoming.constants[size])
                        if type(start) is int and length is not None:
                            length &= 4294967295
                            end = start + length
                            written = {p: v for p, v in written.items() if not start <= p < end}
                            saved = {p: v for p, v in saved.items() if not (p < end and p + 8 > start)}
                            if name in HELPER_COPY_SOURCES:
                                source = incoming.aliases[ri(arg_regs[HELPER_COPY_SOURCES[name]])[0]]
                                origins = source.offsets if isinstance(source, PointerAlternatives) else {source} if type(source) is int else set()
                                for origin in origins:
                                    for p, v in state.opaque.items():
                                        if origin <= p < origin + length:
                                            target = start + p - origin
                                            written[target] = written.get(target, 255) & v
                                if name == 'memcpy':
                                    if origins and not (isinstance(source, PointerAlternatives) and source.external):
                                        # The cells copied out of [origin, origin + length) land in the destination range.
                                        copied = TAG_SCALAR
                                        for origin in origins:
                                            for offset, tags in stored_tags.by_offset.items():
                                                if origin - 8 < offset < origin + length:
                                                    copied |= tags
                                        for offset in range(start // 8 * 8, end, 8):
                                            stored_out.add(offset, copied)
                                        copy_precise = True
                                    if len(origins) == 1 and (not (isinstance(source, PointerAlternatives) and source.external)):
                                        origin = next(iter(origins))
                                        saved.update({start + p - origin: v for p, v in state.pointers.items() if origin <= p and p + 8 <= origin + length})
                                    elif origins:
                                        for n in range(max(0, length - 7)):
                                            saved[start + n] = None
                    if not copy_precise and name == 'memcpy' and (
                            incoming.tags[ri('rdi')[0]] & TAG_STACK and incoming.aliases[ri('rdi')[0]] is not False and
                            incoming.tags[ri('rsi')[0]] & TAG_STACK and incoming.aliases[ri('rsi')[0]] is not False):
                        # Cells copied out of the stack land at offsets no store named.
                        stored_out.unknown |= stored_out.everything()
                    params = helper_prototypes()[name].arguments if name not in {'memcpy', 'memset'} else 'void *, const void *, unsigned long' if name == 'memcpy' else 'void *, int, unsigned long'
                    for n, param in enumerate([] if params == 'void' else params.split(',')):
                        if n >= len(arg_regs) or '*' not in param or 'const' in param.split():
                            continue
                        start = incoming.aliases[ri(arg_regs[n])[0]]
                        precise = (effect is not None and n == effect[0] and
                                   type(start) is int and incoming.constants[ri(arg_regs[effect[1]])[0]] is not None)
                        if not precise and (start is None or type(start) is int or isinstance(start, PointerAlternatives)):
                            saved = {p: v for p, v in saved.items() if not isinstance(v, EntryPointer)}
                    effects.append(State(state.defined, state.aliases, state.flags, written, saved, state.constants, state.tags, {}))
                effect = effects[0]
                for branch in effects[1:]:
                    effect = joined(effect, branch)
                opaque, pointers = (effect.opaque, effect.pointers)
                for name in names:
                    if name in {'bpf_map_lookup_elem', 'bpf_map_update_elem', 'bpf_map_delete_elem', 'bpf_perf_event_output'}: continue
                    write_effect = (0, 2) if name in {'memcpy', 'memset'} else HELPER_FULL_WRITES.get(name)
                    if write_effect is None:
                        params = helper_prototypes()[name].arguments
                        if any('*' in param and incoming.tags[ri(arg_regs[n])[0]] & TAG_STACK
                               for n, param in enumerate([] if params == 'void' else params.split(','))
                               if n < len(arg_regs)):
                            cell_tags.clear()
                        continue
                    dst, size = (ri(arg_regs[n])[0] for n in write_effect)
                    start, length = incoming.aliases[dst], incoming.constants[size]
                    if type(start) is int and length is not None:
                        end = start + (length if name in {'memcpy', 'memset'} else length & 4294967295)
                        cell_tags = {p: v for p, v in cell_tags.items() if not (p < end and p + 8 > start)}
                        if name in HELPER_COPY_SOURCES or name == 'memset':
                            for off_w in range((start + 7) // 8 * 8, end - 6, 8):
                                cell_tags[off_w] = TAG_SCALAR
                    elif incoming.tags[dst] & TAG_STACK:
                        cell_tags.clear()
                for reg in CALLER_SAVED:
                    bits[ri(reg)[0]] = 0
                    alias[ri(reg)[0]] = None
                    constants[ri(reg)[0]] = None
                bits[index['X86_XMM0']] = 0
                alias[index['X86_XMM0']] = None
                constants[index['X86_XMM0']] = None
                bits[rax] = FULL
                alias[rax] = False
                constants[rax] = None
                # A helper returns a scalar or a map-value pointer in rax and
                # clobbers the other caller-saved registers with the scalar tag
                # (X86_SIM_L_HELPER_REGISTER_CLOBBERS); memcpy/memset keep any tag.
                helper_call = all(name not in {'memcpy', 'memset'} for name in names)
                tg = [(TAG_SCALAR if helper_call else TAG_ALL) if n in caller_saved_regs else t for n, t in enumerate(tg)]
                tg[rax] = (TAG_MAP_VALUE if set(names) == {'bpf_map_lookup_elem'} else
                           TAG_SCALAR | TAG_MAP_VALUE if helper_call else TAG_ALL)
                after_helper = State(tuple(bits), tuple(alias), 0, opaque, pointers, tuple(constants), tuple(tg), cell_tags)
                if op == 'jmp':
                    return_from(after_helper)
                else:
                    push(context, next_pc, after_helper)
            code = [v for kind, v in choices if kind == 'code']
            if not choices and (not names):
                code = [direct]
            for target in code:
                bits, alias = (list(state.defined), list(state.aliases))
                constants = list(state.constants)
                child = context + (addr,)
                if addr in context:
                    child = context[:context.index(addr) + 1]
                cell_tags.clear()
                at = alias[rsp]
                alias[rsp] = at - 8 if type(at) is int else None
                if type(alias[rsp]) is int:
                    if stack_value_offsets is not None:
                        # The pushed return address keeps a CODE-tagged ghost cell.
                        stack_value_offsets.add(alias[rsp])
                    for j in range(8):
                        opaque.pop(alias[rsp] + j, None)
                    pointers[alias[rsp]] = frozenset({ReturnAddress(context, next_pc)})
                stored_out.add(alias[rsp] if type(alias[rsp]) is int else None, TAG_CODE)
                push(child, target, State(tuple(bits), tuple(alias), flags, opaque, pointers, tuple(constants), tuple(tg), cell_tags))
        elif op == 'ret':
            return_from(state)
        elif op == 'jmp':
            for target in [v for kind, v in targets.get(addr, ()) if kind == 'code'] if decode.is_indirect_branch(insn) else [direct]:
                push(context, target, state, backedge=target <= addr)
        else:
            if op in decode.CC_AUX and op.startswith('j'):
                push(context, direct, state, backedge=direct <= addr)
            if next_pc is not None:
                push(context, next_pc, state)
    if incoming_states is not None:
        incoming_states.update(states)
    return -lowest_stack
