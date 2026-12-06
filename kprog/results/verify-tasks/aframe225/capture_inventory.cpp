#include "llvm/Analysis/ValueTracking.h"
#include "llvm/IR/Constants.h"
#include "llvm/IR/Instructions.h"
#include "llvm/IR/Module.h"
#include "llvm/IRReader/IRReader.h"
#include "llvm/Support/SourceMgr.h"
#include "llvm/Support/JSON.h"
#include "llvm/Support/FormatVariadic.h"
#include <algorithm>
using namespace llvm;
int main(int argc,char**argv){
 LLVMContext C;SMDiagnostic E;auto M=parseIRFile(argv[1],E,C);if(!M)return 1;
 json::Array Functions;
 for(auto &F:*M)if(!F.isDeclaration()){
  std::vector<std::pair<int64_t,AllocaInst*>> Allocas;json::Array Calls;
  for(auto &B:F)for(auto &I:B){
   if(auto *A=dyn_cast<AllocaInst>(&I)) if(auto *N=dyn_cast<ConstantInt>(A->getArraySize()))
    Allocas.emplace_back(N->getZExtValue()*M->getDataLayout().getTypeAllocSize(A->getAllocatedType()).getFixedValue(),A);
   if(auto *Call=dyn_cast<CallBase>(&I))if(auto *Callee=Call->getCalledFunction())if(!Callee->isDeclaration()){
    json::Object O{{"caller_block",B.getName().str()},{"callee",Callee->getName().str()},{"arguments",int64_t(Call->arg_size())}};
    if(Call->arg_size())if(auto *A=dyn_cast<AllocaInst>(getUnderlyingObject(Call->getArgOperand(0)))){
     O["capture_alloca"]=A->getName().str(); O["capture_bytes"]=int64_t(M->getDataLayout().getTypeAllocSize(A->getAllocatedType()).getFixedValue());
     if(auto *S=dyn_cast<StructType>(A->getAllocatedType()))O["capture_fields"]=int64_t(S->getNumElements());
    }
    Calls.push_back(std::move(O));
   }
  }
  std::sort(Allocas.rbegin(),Allocas.rend());json::Array Largest;
  for(size_t N=0;N<std::min(size_t(5),Allocas.size());++N){auto [Bytes,A]=Allocas[N];json::Object O{{"name",A->getName().str()},{"bytes",Bytes},{"block",A->getParent()->getName().str()}};if(auto *S=dyn_cast<StructType>(A->getAllocatedType()))O["fields"]=int64_t(S->getNumElements());Largest.push_back(std::move(O));}
  Functions.push_back(json::Object{{"function",F.getName().str()},{"largest_allocations",std::move(Largest)},{"internal_calls",std::move(Calls)}});
 }
 outs()<<formatv("{0:2}\n",json::Value(std::move(Functions)));
}
