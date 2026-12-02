from pathlib import Path
p=Path('kprog/x86/packet_bounds_ir.cpp');s=p.read_text()
a='    if (section!="kprobe" && !section.starts_with("kprobe/")) continue;'
b='    if (section!="kprobe" && !section.starts_with("kprobe/") &&\n        section!="tracepoint" && !section.starts_with("tracepoint/")) continue;'
assert s.count(a)==1;s=s.replace(a,b)
a='''      auto *base=GetPointerBaseWithConstantOffset(context_origin(load->getPointerOperand()),
          offset,module.getDataLayout());'''
b='''      Value *address=context_origin(load->getPointerOperand());
      // LEA may already have put the displacement in an integer address.
      // Recover only an exact 64-bit pointer round trip plus a constant.
      if (auto *cast=dyn_cast<IntToPtrInst>(address)) {
        Value *integer=cast->getOperand(0);
        if (integer->getType()->isIntegerTy(64)) {
          if (auto *add=dyn_cast<BinaryOperator>(integer))
            if (add->getOpcode()==Instruction::Add)
              for (unsigned side=0;side<2;++side)
                if (auto *constant=dyn_cast<ConstantInt>(add->getOperand(side)))
                  { offset=constant->getSExtValue();integer=add->getOperand(1-side);break; }
          if (auto *pointer=dyn_cast<PtrToIntInst>(integer)) address=pointer->getOperand(0);
          else continue;
        } else continue;
      }
      int64_t folded=0;
      auto *base=GetPointerBaseWithConstantOffset(context_origin(address),
          folded,module.getDataLayout());
      offset=(APInt(64,offset)+APInt(64,folded)).getSExtValue();'''
assert s.count(a)==1;s=s.replace(a,b);p.write_text(s)
