from pathlib import Path
import subprocess,difflib,ast
D=Path(__file__).parent;patch=[]
f='kprog/x86/micro-prog/x86_abi.py';a=subprocess.check_output(['git','show','HEAD:'+f],text=True);b=a
def edit(old,new):
 global b
 assert b.count(old)==1,old
 b=b.replace(old,new)
edit('return_sites_by_pc=None, incoming_states=None, cfg_edges=None, packet_abi=True):','return_sites_by_pc=None, incoming_states=None, cfg_edges=None, packet_abi=True, stack_value_reads=None):')
edit('stack_value_offsets, return_sites_by_pc, incoming_states, cfg_edges, packet_abi)','stack_value_offsets, return_sites_by_pc, incoming_states, cfg_edges, packet_abi, stack_value_reads)')
edit('return_sites_by_pc, incoming_states, cfg_edges, packet_abi):','return_sites_by_pc, incoming_states, cfg_edges, packet_abi, stack_value_reads):')
edit('    def return_from(state):\n        stack = state.aliases[rsp]', '''    def remember_stack_read(location):
        if stack_value_reads is None or location is False:
            return
        if isinstance(location, PointerAlternatives):
            stack_value_reads.update(location.offsets)
        else:
            stack_value_reads.add(location)

    def return_from(state):
        stack = state.aliases[rsp]
        remember_stack_read(stack)''')
edit('        def read_alias(location, width):\n            if type(location) is int:', '        def read_alias(location, width):\n            remember_stack_read(location)\n            if type(location) is int:')
edit("        elif op == 'pop':\n            width", "        elif op == 'pop':\n            remember_stack_read(alias[rsp])\n            width")
ast.parse(b);patch.extend(difflib.unified_diff(a.splitlines(True),b.splitlines(True),fromfile='a/'+f,tofile='b/'+f))
f='kprog/x86/micro-prog/generate_micro_sim_proofs.py';a=subprocess.check_output(['git','show','HEAD:'+f],text=True);b=a
edit('    stack_value_offsets = set()\n    stack_bytes = check_definedness(', '    stack_value_offsets = set()\n    stack_value_reads = set()\n    stack_bytes = check_definedness(')
edit('        packet_abi=kind != "raw")', '        packet_abi=kind != "raw", stack_value_reads=stack_value_reads)')
edit("    lines.append('#define X86_SIM_STACK_VALUE_WORDS(M) ' +", '''    # Auxiliary cells represent values read by the native instruction stream.
    # An unknown read keeps the complete set of possible written cells.
    if None not in stack_value_reads:
        stack_value_words = [i for i in stack_value_words if i * 8 - stack_storage in stack_value_reads]
    lines.append('#define X86_SIM_STACK_VALUE_WORDS(M) ' +''')
ast.parse(b);patch.extend(difflib.unified_diff(a.splitlines(True),b.splitlines(True),fromfile='a/'+f,tofile='b/'+f))
(D/'readset.patch').write_text(''.join(patch));print('patch lines',len(patch))
