#include "llvm/IRReader/IRReader.h"
#include "llvm/IR/Module.h"
#include "llvm/IR/Instructions.h"
#include "llvm/IR/ModuleSlotTracker.h"
#include "llvm/Analysis/ValueTracking.h"
#include "llvm/Support/SourceMgr.h"
#include "llvm/ADT/SmallPtrSet.h"
using namespace llvm;
int main(int argc,char **argv) {
 LLVMContext C; SMDiagnostic E; auto M=parseIRFile(argv[1],E,C); if(!M)return 1;
 ModuleSlotTracker ST(M.get());
 for(auto &F:*M)if(!F.isDeclaration()){
  ST.incorporateFunction(F); SmallVector<Value*,32> Work;
  for(auto &B:F)for(auto &I:B)if(I.getName()=="arrayidx2227185.i.i.i" ||
    I.getName()=="do.body3250986.i.i" || ST.getLocalSlot(&I)==69731)Work.push_back(&I);
  if(Work.empty())continue;
  auto *L=dyn_cast<LoadInst>(Work[0]);
  int64_t CaptureOffset=0;
  auto *Capture=GetPointerBaseWithConstantOffset(L->getPointerOperand(),CaptureOffset,M->getDataLayout());
  for(auto &B:F)for(auto &I:B)if(auto *S=dyn_cast<StoreInst>(&I)){
   int64_t O=0;auto *Root=GetPointerBaseWithConstantOffset(S->getPointerOperand(),O,M->getDataLayout());
   if(Root==Capture && O==CaptureOffset){
    outs()<<"capture_store offset="<<O<<" block="<<B.getName()<<" value="; S->getValueOperand()->printAsOperand(outs(),false,ST);outs()<<"\n";
    Work.insert(Work.begin(),S->getValueOperand());
   }
  }
  outs()<<"function="<<F.getName()<<"\n";
  SmallPtrSet<Value*,32> Seen;
  for(unsigned N=0;N<Work.size() && N<500;++N){
   auto *V=Work[N]; if(!Seen.insert(V).second)continue;
   outs()<<"value=";V->printAsOperand(outs(),false,ST);
   if(auto *I=dyn_cast<Instruction>(V)) {
    outs()<<" block="<<I->getParent()->getName()<<" opcode="<<I->getOpcodeName()<<" type="<<*I->getType()<<" operands=";
    for(auto &O:I->operands())if(!isa<BasicBlock>(O)){O->printAsOperand(outs(),false,ST);outs()<<",";}
    if(isa<LoadInst>(I)||isa<GetElementPtrInst>(I)||isa<PHINode>(I)||isa<SelectInst>(I))
      for(auto &O:I->operands())if(isa<Instruction>(O))Work.push_back(O);
   }
   outs()<<"\n";
   if((isa<AllocaInst>(V)&&V!=Capture)||isa<Argument>(V))for(auto *U:V->users()){
    outs()<<" root_use="; U->printAsOperand(outs(),false,ST);
    if(auto *I=dyn_cast<Instruction>(U)){outs()<<" opcode="<<I->getOpcodeName()<<" operands=";
     for(auto &O:I->operands())if(!isa<BasicBlock>(O)){O->printAsOperand(outs(),false,ST);outs()<<",";}
     Work.push_back(U);
    }outs()<<"\n";
   }
  }
 }
}
