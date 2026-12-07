exec(open('/workspaces/kprog-raw/xframe193/analyze-capture.py').read().split('pattern=re.compile')[0])
slots={-280,-312,-320,-400,-416,-480}
rows=[]
for n in range(len(code)//8):
 op,regs,off,imm=struct.unpack_from('<BBhi',code,n*8)
 if op&7 in (2,3) and regs&15==10 and off in slots:
  rows.append({'B':n,'slot':off,'source':source(n)})
(R/'slot-producers.json').write_text(json.dumps(rows,indent=2)+'\n')
for r in rows:
 if 29000<=r['B']<=39400:print(json.dumps(r))
