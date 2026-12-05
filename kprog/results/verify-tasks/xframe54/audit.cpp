#define main shaping_main
#include "/var/tmp/kprog-worktrees/kprog-xframe54/kprog/x86/packet_bounds_ir.cpp"
#undef main
#include "llvm/IR/ModuleSlotTracker.h"
#include "llvm/Support/JSON.h"
int main(int argc,char **argv) {
 LLVMContext c; SMDiagnostic e; auto m=parseIRFile(argv[1],e,c);if(!m)return 1;
 ModuleSlotTracker slots(m.get());
 for(auto &f:*m) {if(f.isDeclaration())continue; slots.incorporateFunction(f);
  for(auto &i:instructions(f))if(auto *a=dyn_cast<AllocaInst>(&i)) {
   std::string name,type;raw_string_ostream ns(name),ts(type);
   a->printAsOperand(ns,false,slots);a->getAllocatedType()->print(ts);
   json::Array uses;unsigned volatile_accesses=0;
   for(auto *u:a->users()) {
    auto *ins=dyn_cast<Instruction>(u);json::Object r;
    r["opcode"]=ins?ins->getOpcodeName():"noninstruction";
    if(auto *call=dyn_cast<CallBase>(u))r["callee"]=call->getCalledFunction()?call->getCalledFunction()->getName():"indirect";
    if(auto *l=dyn_cast<LoadInst>(u)){r["volatile"]=l->isVolatile();r["width"]=int64_t(m->getDataLayout().getTypeStoreSize(l->getType()).getFixedValue());volatile_accesses+=l->isVolatile();}
    if(auto *s=dyn_cast<StoreInst>(u)){r["volatile"]=s->isVolatile();r["width"]=int64_t(m->getDataLayout().getTypeStoreSize(s->getValueOperand()->getType()).getFixedValue());volatile_accesses+=s->isVolatile();r["address_escapes"]=s->getValueOperand()==a;}
    uses.push_back(std::move(r));
   }
   json::Object row;row["function"]=f.getName();row["alloca"]=name;row["type"]=type;
   row["candidate_eligible"]=verifier_shaping::private_pointer_cell(a);row["volatile_accesses"]=int64_t(volatile_accesses);row["uses"]=std::move(uses);
   outs()<<json::Value(std::move(row))<<'\n';
  }
 }
}
