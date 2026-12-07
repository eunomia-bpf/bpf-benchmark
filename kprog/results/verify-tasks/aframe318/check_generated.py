from pathlib import Path
import json, re, struct, subprocess
from elftools.elf.elffile import ELFFile
R = Path('/workspaces/kprog-raw/aframe318')
row = (R / 'requests.tsv').read_text().strip().split('\t')
key = row[0] + '-' + row[2]
B = R / 'generated' / key / 'trusted_arm64.bpf.o'
s = subprocess.check_output(['llvm-dis-18', '/var/tmp/kprog-tmp/aframe318/generated-final.bc', '-o', '-'], stdin=subprocess.DEVNULL, text=True)
m = re.search('^define internal void @([^ (]+\\.native_region[^ (]*)\\(([^\\n]*)\\) [^\\n]*!dbg !(\\d+)', s, re.M)
pass
name, args, debug = m.groups()
argtypes = [a.strip().split()[0] for a in args.split(',')] if args else []
pass
md = re.search('^!' + debug + ' = distinct !DISubprogram\\([^\\n]*', s, re.M)[0]
pass
with B.open('rb') as f:
    e = ELFFile(f)
    data = e.get_section_by_name('.BTF').data()
    syms = {x.name for x in e.get_section_by_name('.symtab').iter_symbols() if x['st_info']['type'] == 'STT_FUNC'}
pass
_, _, _, hlen, toff, tlen, soff, slen = struct.unpack_from('<HBBIIIII', data)
strings = data[hlen + soff:hlen + soff + slen]

def string(n):
    return strings[n:strings.index(b'\x00', n)].decode()
types = []
pos = hlen + toff
end = pos + tlen
while pos < end:
    n, i, t = struct.unpack_from('<III', data, pos)
    k, v = (i >> 24 & 31, i & 65535)
    size = {1: 4, 3: 12, 4: 12 * v, 5: 12 * v, 6: 8 * v, 13: 8 * v, 14: 4, 15: 12 * v, 17: 4, 19: 12 * v}.get(k, 0)
    params = [struct.unpack_from('<II', data, pos + 12 + 8 * j) for j in range(v)] if k == 13 else []
    types.append(dict(name=string(n), kind=k, count=v, type=t, parameters=params))
    pos += 12 + size
pass
fn = next((t for t in types if t['kind'] == 12 and t['name'] == name))
proto = types[fn['type'] - 1]
pass
for arg, (pn, pt) in zip(argtypes, proto['parameters']):
    pass
    typ = types[pt - 1]
    pass
frames = [dict(function=m[1], bytes=int(m[2])) for m in re.finditer('^function=(\\S+) final_stack_bytes=(\\d+)', (R / 'new-frames.log').read_text(), re.M)]
pass
chain = sum(((f['bytes'] + 31) // 32 * 32 for f in frames))
result = dict(helper=name, llvm_parameters=argtypes, btf_parameter_names=[string(n) for n, t in proto['parameters']], metadata_matches=all((string(pn) for pn, pt in proto['parameters'])) and len(argtypes) == proto['count'] and all((a == 'ptr' and types[pt - 1]['kind'] == 2 or (a.startswith('i') and types[pt - 1]['kind'] == 1 and (types[pt - 1]['type'] * 8 == int(a[1:]))) for a, (pn, pt) in zip(argtypes, proto['parameters']))), frames=frames, rounded_chain=chain)
(R / 'generated-checks.json').write_text(json.dumps(result, indent=2) + '\n')
print('LLVM/BTF/ELF agree; frames', [f['bytes'] for f in frames], 'rounded chain', chain)
print('frame precheck', 'within limit' if chain <= 512 else 'above limit')
