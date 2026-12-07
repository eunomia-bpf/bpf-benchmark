#include "llvm/Analysis/ValueTracking.h"
#include "llvm/IR/Instructions.h"
#include "llvm/IR/Dominators.h"
#include "llvm/IR/IntrinsicInst.h"
#include "llvm/IR/Module.h"
#include "llvm/IRReader/IRReader.h"
#include "llvm/Support/SourceMgr.h"
#include "llvm/Support/raw_ostream.h"
using namespace llvm;
int main(int argc,char **argv){LLVMContext C;SMDiagnostic E;auto M=parseIRFile(argv[1],E,C);if(!M)return 2;
for(auto &F:*M){if(F.isDeclaration())continue;DominatorTree DT(F); CallInst *Helper=nullptr; for(auto &BB:F)for(auto &II:BB)if(auto *Call=dyn_cast<CallInst>(&II))if(Call->getCalledFunction()&&Call->getCalledFunction()->getName().ends_with(".capture.capture"))Helper=Call; unsigned N=0;for(auto &B:F)for(auto &I:B){++N;SmallVector<std::pair<Value*,StringRef>,4> P;
if(auto *L=dyn_cast<LoadInst>(&I))P.push_back({L->getPointerOperand(),"load"});
if(auto *S=dyn_cast<StoreInst>(&I))P.push_back({S->getPointerOperand(),"store"});
if(auto *Call=dyn_cast<CallBase>(&I)){for(auto &Arg:Call->args())if(Arg->getType()->isPointerTy())P.push_back({Arg.get(),Call->getCalledFunction()?Call->getCalledFunction()->getName():StringRef("indirect-call")});}
for(auto &KV:P){auto *A=dyn_cast<AllocaInst>(getUnderlyingObject(KV.first));if(!A||(!A->getName().empty()&&A->getName()!="__a64_memory_value2916566.i.i"))continue;
if(A->getAllocationSize(M->getDataLayout())->getFixedValue()!=128)continue; outs()<<"function="<<F.getName()<<" object=";A->printAsOperand(outs(),false);outs()<<" instruction="<<N<<" block="<<B.getName()<<" operation="<<KV.second<<" direct="<<(KV.first->stripPointerCasts()==A); if(auto *Store=dyn_cast<StoreInst>(&I)){int64_t Offset=0;auto *Base=GetPointerBaseWithConstantOffset(Store->getPointerOperand(),Offset,M->getDataLayout());outs()<<" constant_offset="<<(Base==A)<<" offset="<<Offset<<" bytes="<<M->getDataLayout().getTypeStoreSize(Store->getValueOperand()->getType()).getFixedValue()<<" value_name="<<Store->getValueOperand()->getName()<<" volatile="<<Store->isVolatile()<<" atomic="<<Store->isAtomic()<<" dominates_helper="<<"not_computed";}outs()<<"\n";}
}}
}
