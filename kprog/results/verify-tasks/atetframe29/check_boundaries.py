exec(open('/workspaces/kprog-raw/atetframe29/check.py').read().split('rows=[];rng=')[0])
rows=[]
seed='    STD $r1, %stack.0, 0\n    $r2 = LDD %stack.0, 0\n    STD $r2, %stack.1, 0\n'
body='  bb.0:\n'+seed+'    STW_imm 7, %stack.0, 0\n    $r3 = LDD %stack.1, 0\n'
out,rec=v.recompute_frame_bytes(head+body)
assert 'STW_imm 7' in out
rows.append(dict(case='partial-store-retained',passed=True))
body='  bb.0:\n    STD $r1, %stack.0, 0 :: (volatile store (s64))\n    $r2 = LDD %stack.0, 0 :: (volatile load (s64))\n    STD $r2, %stack.1, 0\n    $r3 = LDD %stack.1, 0\n'
out,rec=v.recompute_frame_bytes(head+body)
assert out.count('volatile')==2 and out.count('%stack.0')==2
rows.append(dict(case='volatile-accesses-retained',passed=True))
body='  bb.0:\n    successors: %bb.1, %bb.2\n'+seed+'  bb.1:\n    successors: %bb.3\n    STW_imm 1, %stack.0, 0\n  bb.2:\n    successors: %bb.3\n    STW_imm 2, %stack.0, 0\n  bb.3:\n    $r3 = LDD %stack.0, 0\n'
out,rec=v.recompute_frame_bytes(head+body)
assert '$r3 = LDD %stack.0, 0' in out
rows.append(dict(case='different-predecessor-low-bytes',passed=True))
Path('/workspaces/kprog-raw/atetframe29/boundary-checks.json').write_text(json.dumps(rows,indent=2)+'\n');print('boundary cases',len(rows),'passed')
