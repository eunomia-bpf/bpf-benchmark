from pathlib import Path
p=Path('kprog/x86/packet_bounds_ir.cpp')
s=p.read_text()
anchor='// The interpreter\'s private arena is a local memory block.'
addition='''// Linux's supported 64-bit native targets allocate map values in the
// negative half of the address domain. An unchanged map lookup result is
// therefore either zero or negative. Express its existing sign predicate as
// the equivalent null predicate; derived pointers and other helpers retain
// their numeric comparisons.
static unsigned canonical_map_lookup_sign_tests(Module &module) {
  unsigned count=0;
  for (auto &function:module) for (auto &instruction:instructions(function)) {
    auto *compare=dyn_cast<ICmpInst>(&instruction);
    if (!compare || !compare->getOperand(0)->getType()->isIntegerTy(64)) continue;
    Value *value=compare->getOperand(0);
    auto *boundary=dyn_cast<ConstantInt>(compare->getOperand(1));
    auto predicate=compare->getPredicate();
    if (!boundary) {
      boundary=dyn_cast<ConstantInt>(value);
      value=compare->getOperand(1);predicate=compare->getSwappedPredicate();
    }
    if (!boundary) continue;
    bool negative=(predicate==ICmpInst::ICMP_SLT && boundary->isZero()) ||
                  (predicate==ICmpInst::ICMP_SLE && boundary->isMinusOne());
    bool nonnegative=(predicate==ICmpInst::ICMP_SGE && boundary->isZero()) ||
                     (predicate==ICmpInst::ICMP_SGT && boundary->isMinusOne());
    if (!negative && !nonnegative) continue;
    auto *bits=dyn_cast<PtrToIntInst>(value);
    auto *lookup=bits?dyn_cast<CallInst>(bits->getPointerOperand()):nullptr;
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
'''
assert s.count(anchor)==1
s=s.replace(anchor, addition+anchor)
anchor='  unsigned helper_memory=describe_helper_memory(*module);'
assert s.count(anchor)==1
s=s.replace(anchor,anchor+'\n  unsigned map_signs=canonical_map_lookup_sign_tests(*module);')
anchor='  errs()<<"native SKB packet endpoints canonicalized="<<packet_ends'
assert s.count(anchor)==1
s=s.replace(anchor, '  errs()<<"map lookup sign predicates canonicalized="<<map_signs<<'+repr(chr(10))+';'+chr(10)+anchor)
p.write_text(s)
