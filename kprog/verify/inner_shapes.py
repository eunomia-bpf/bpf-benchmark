#!/usr/bin/env python3
"""Inner-map shapes of the map-in-map definitions of a BPF object, read from its BTF.

usage: inner_shapes.py OBJECT.bpf.o  -> JSON {outer map name: {map_type, key_size, value_size, max_entries, map_flags}}
The application creates each outer map from the object's BTF map definition (`__array(values, inner_t)`), so the
kernel's inner-map template has the inner definition's shape; verify_guest.py creates the outer map with that template.
"""
import json, struct, sys

def sections(elf):
    shoff, shentsize, shnum, shstrndx = struct.unpack_from('<Q10xHHH', elf, 0x28)[0], *struct.unpack_from('<HHH', elf, 0x3A)
    hdrs = [struct.unpack_from('<IIQQQQIIQQ', elf, shoff + i * shentsize) for i in range(shnum)]
    names = hdrs[shstrndx]
    out = {}
    for h in hdrs:
        n = elf[names[4] + h[0]:elf.index(b'\0', names[4] + h[0])].decode()
        out[n] = elf[h[4]:h[4] + h[5]]
    return out

def parse_btf(b):
    _, _, _, hdr_len, type_off, type_len, str_off, str_len = struct.unpack_from('<HBBIIIII', b, 0)
    strs = b[hdr_len + str_off:hdr_len + str_off + str_len]
    def name(o): return strs[o:strs.index(b'\0', o)].decode()
    types, p, end = [None], hdr_len + type_off, hdr_len + type_off + type_len
    while p < end:
        n, info, size = struct.unpack_from('<III', b, p); p += 12
        kind, vlen = (info >> 24) & 31, info & 0xffff
        t = dict(name=name(n), kind=kind, size=size, vlen=vlen)
        if kind == 1: p += 4
        elif kind == 3: t['elem'], _, t['n'] = struct.unpack_from('<III', b, p); p += 12
        elif kind in (4, 5):
            t['m'] = [struct.unpack_from('<III', b, p + 12 * i) for i in range(vlen)]; p += 12 * vlen
        elif kind == 6: p += 8 * vlen
        elif kind == 19: p += 12 * vlen
        elif kind == 13: p += 8 * vlen
        elif kind == 14: p += 4
        elif kind == 15:
            t['v'] = [struct.unpack_from('<III', b, p + 12 * i) for i in range(vlen)]; p += 12 * vlen
        elif kind == 17: p += 4
        t['ref'] = size
        types.append(t)
    return types, name

def main(path):
    elf = open(path, 'rb').read()
    types, name = parse_btf(sections(elf)['.BTF'])
    def strip(i):
        while types[i]['kind'] in (8, 9, 10, 11, 18): i = types[i]['ref']
        return i
    def sizeof(i):
        t = types[strip(i)]
        if t['kind'] == 3: return t['n'] * sizeof(t['elem'])
        return t['size']
    def parse_def(i):
        t = types[strip(i)]
        d, inner = {}, None
        for n, ty, off in t['m']:
            f, tt = name(n), types[strip(ty)]
            if f in ('type', 'max_entries', 'map_flags', 'key_size', 'value_size'):
                d[f] = types[tt['ref']]['n']
            elif f in ('key', 'value'): d[f + '_size'] = sizeof(tt['ref']) if tt['kind'] == 2 else None
            elif f == 'values': inner = types[strip(tt['elem'])]['ref']
        return d, inner
    out = {}
    for t in types[1:]:
        if t['kind'] == 15 and t['name'] == '.maps':
            for var, _, _ in t['v']:
                v = types[var]
                d, inner = parse_def(v['ref'])
                if inner is not None:
                    i, _ = parse_def(inner)
                    out[v['name']] = dict(map_type=i['type'], key_size=i.get('key_size', 0), value_size=i.get('value_size', 0),
                                          max_entries=i.get('max_entries', 0), map_flags=i.get('map_flags', 0))
    print(json.dumps(out, indent=1))

if __name__ == '__main__': main(sys.argv[1])
