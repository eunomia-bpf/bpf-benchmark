"""Focused half-lifetime proof on the retained machine program."""
import gzip, json, re, sys
from pathlib import Path
root = Path(sys.argv[1]); scratch = Path(sys.argv[2]); raw = Path(sys.argv[3])
sys.path.insert(0, str(root / 'kprog'))
import verifier_shaping as v
source = scratch / 'baseline.packed.mir'
text = source.read_text(); docs = text.split('\n---\n'); report = []
for di, doc in enumerate(docs):
    if 'body:             |' not in doc: continue
    head, body = doc.split('body:             |', 1); blocks = v.machine_blocks(body)
    changes = {}; removed = set()
    for slot in (334, 321, 318, 316):
        accesses = {}; rmw = {}; refs = []; init = None; loads = set(); stores = set()
        for n, block in blocks.items():
            lines = block['lines']
            for i, line in enumerate(lines):
                if not re.search(r'%stack\.' + str(slot) + r'(?!\d)', line): continue
                refs.append((n, i))
                ld = re.fullmatch(r'\s*\$r(\d+) = LDD %stack\.' + str(slot) + r', 0', line)
                st = re.fullmatch(r'\s*STD killed \$r(\d+), %stack\.' + str(slot) + r', 0', line)
                assert ld or st, (slot, n, i, 'non-private access')
                if st:
                    stores.add((n, i))
                    if n == next(iter(blocks)) and i and lines[i-1].strip() == f'$r{st[1]} = MOV_ri 0':
                        assert init is None
                        init = n, i
                    continue
                loads.add((n, i)); reg = ld[1]
                def shift(j, op, r=reg):
                    return j < len(lines) and lines[j].strip() == f'$r{r} = {op}_ri killed $r{r}, 32'
                if shift(i+1, 'SLL') and shift(i+2, 'SRL'):
                    read_half = 0; after = i+3
                else:
                    assert shift(i+1, 'SRL'), (slot, n, i, 'unclassified load')
                    read_half = 1
                    after = i+3 if shift(i+2, 'SLL') else i+2
                matched = False
                for j in range(after+1, min(after+5, len(lines))):
                    op = re.fullmatch(r'\s*\$r'+reg+r' = OR_rr killed \$r'+reg+r', killed \$r(\d+)', lines[j])
                    if not op or j+1 >= len(lines) or lines[j+1].strip() != f'STD killed $r{reg}, %stack.{slot}, 0': continue
                    second = op[1]; middle = [x.strip() for x in lines[after:j]]
                    assert second != reg
                    copy = re.fullmatch(r'\$w'+second+r' = COPY \$w\d+, implicit-def \$r'+second, middle[0]) if middle else None
                    write_half = 1-read_half
                    expected = [f'$r{second} = SLL_ri killed $r{second}, 32'] if write_half else [f'$r{second} = SLL_ri killed $r{second}, 32', f'$r{second} = SRL_ri killed $r{second}, 32']
                    assert (copy and middle[1:] == (expected[:1] if write_half else [])) or middle == expected, (slot,n,i,'source half')
                    # Both halves of the preserve operand must be masked.
                    assert after == i+3
                    accesses[n,j+1] = True, write_half
                    rmw[n,j+1] = dict(load=(n,i), register=reg, retained_half=read_half)
                    matched = True; break
                if not matched:
                    accesses[n,i] = False, read_half
        assert init is not None and stores == set(rmw) | {init}
        assert loads == {x['load'] for x in rmw.values()} | {p for p,(write,_) in accesses.items() if not write}
        preserve, needs_entry = v.packed_half_lifetimes(blocks, accesses, 0, 1)
        dead = [p for p in rmw if not preserve[p]]
        item = dict(slot=slot, entry_store=dict(block=init[0], index=init[1]), entry_required=needs_entry,
                    half_reads=[dict(block=n,index=i,half=half) for (n,i),(write,half) in accesses.items() if not write],
                    stores=[dict(block=n,index=i,written_half=accesses[n,i][1],preserve=preserve[n,i],**rmw[n,i]) for n,i in rmw])
        for p in dead:
            n,i = rmw[p]['load']; changes[n,i] = f'    $r{rmw[p]["register"]} = MOV_ri 0'
        if not needs_entry: removed.add(init)
        item.update(dead_preserve_reads=len(dead), entry_removed=not needs_entry)
        report.append(item)
    for n,b in blocks.items():
        for i,line in enumerate(b['lines']): b['lines'][i] = '' if (n,i) in removed else changes.get((n,i),line)
    docs[di] = head+'body:             |\n'+'\n'.join(b['label']+'\n'+'\n'.join(b['lines']) for b in blocks.values())+'\n'
(scratch/'focused.packed.mir').write_text('\n---\n'.join(docs))
(raw/'half-lifetimes.json').write_text(json.dumps(report,indent=2)+'\n')
for x in report: print(json.dumps({k:x[k] for k in ('slot','entry_required','dead_preserve_reads','entry_removed')}))
