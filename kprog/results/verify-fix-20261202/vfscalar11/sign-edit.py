from pathlib import Path
p=Path('kprog/x86/packet_bounds_ir.cpp')
s=p.read_text()
anchor="// The interpreter's private arena is a local memory block."
addition="""// An unchanged Linux map lookup is null or a negative kernel address.
// LLVM may retain its sign comparison as an integer or fold ptrtoint into
// a pointer comparison. Both spellings express the same null predicate.
static unsigned canonical_map_lookup_sign_tests(Module &module) {
  unsigned count=0;
  for (auto &function:module) for (auto &instruction:instructions(function)) {
    auto *compare=dyn_cast<ICmpInst>(&instruction);
    if (!compare) continue;
    bool pointer=compare->getOperand(0)->getType()->isPointerTy();
    if (!pointer && !compare->getOperand(0)->getType()->isIntegerTy(64)) continue;
    Value *value=compare->getOperand(0);
    auto *boundary=dyn_cast<Constant>(compare->getOperand(1));
    auto predicate=compare->getPredicate();
    if (!boundary) {
      boundary=dyn_cast<Constant>(value);
      value=compare->getOperand(1);predicate=compare->getSwappedPredicate();
    }
    if (!boundary) continue;
    auto *integer=dyn_cast<ConstantInt>(pointer ?
        ConstantExpr::getPtrToInt(boundary,Type::getInt64Ty(module.getContext())) : boundary);
    if (!integer) continue;
    bool negative=(predicate==ICmpInst::ICMP_SLT && integer->isZero()) ||
                  (predicate==ICmpInst::ICMP_SLE && integer->isMinusOne());
    bool nonnegative=(predicate==ICmpInst::ICMP_SGE && integer->isZero()) ||
                     (predicate==ICmpInst::ICMP_SGT && integer->isMinusOne());
    if (!negative && !nonnegative) continue;
    auto *bits=dyn_cast<PtrToIntInst>(value);
    auto *lookup=dyn_cast_or_null<CallInst>(pointer?value:bits?bits->getPointerOperand():nullptr);
    if (!lookup || lookup->arg_size()!=2) continue;
    auto *target=dyn_cast<ConstantExpr>(lookup->getCalledOperand());
    if (!target || target->getOpcode()!=Instruction::IntToPtr) continue;
    auto *number=dyn_cast<ConstantInt>(target->getOperand(0));
    if (!number || number->getValue()!=BPF_FUNC_map_lookup_elem) continue;
    compare->setPredicate(negative?ICmpInst::ICMP_NE:ICmpInst::ICMP_EQ);
    compare->setOperand(0,lookup);
    compare->setOperand(1,ConstantPointerNull::get(cast<PointerType>(lookup->getType())));
    ++count;
  }
  return count;
}
"""
assert s.count(anchor)==1
s=s.replace(anchor,addition+anchor)
anchor='  unsigned helper_memory=describe_helper_memory(*module);'
assert s.count(anchor)==1
s=s.replace(anchor,anchor+'\n  unsigned map_signs=canonical_map_lookup_sign_tests(*module);')
anchor='  errs()<<"native SKB packet endpoints canonicalized="<<packet_ends'
assert s.count(anchor)==1
s=s.replace(anchor,'  errs()<<"map lookup sign predicates canonicalized="<<map_signs<<"'+chr(92)+'n";'+chr(10)+anchor)
p.write_text(s)
