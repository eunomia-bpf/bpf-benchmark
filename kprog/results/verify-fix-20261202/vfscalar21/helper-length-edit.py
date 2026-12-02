from pathlib import Path
p=Path('kprog/x86/packet_bounds_ir.cpp')
s=p.read_text()
old="""      call->setMemoryEffects(MemoryEffects::inaccessibleOrArgMemOnly());
      call->addParamAttr(0,Attribute::WriteOnly);"""
new="""      // A probe-read length is u32 in a 64-bit BPF argument register.
      // Widen its call operand explicitly so upper register bits are zero.
      if (call->getArgOperand(1)->getType()->isIntegerTy(32)) {
        IRBuilder<> builder(call);
        auto *length=builder.CreateZExt(call->getArgOperand(1),builder.getInt64Ty());
        SmallVector<Type *,3> arguments;
        for (auto &argument:call->args()) arguments.push_back(argument->getType());
        arguments[1]=length->getType();
        call->mutateFunctionType(FunctionType::get(call->getType(),arguments,false));
        call->setArgOperand(1,length);
      }
      call->setMemoryEffects(MemoryEffects::inaccessibleOrArgMemOnly());
      call->addParamAttr(0,Attribute::WriteOnly);"""
assert s.count(old)==1
p.write_text(s.replace(old,new))
