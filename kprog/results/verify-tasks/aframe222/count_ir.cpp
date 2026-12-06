#include "llvm/IR/Constants.h"
#include "llvm/IR/Module.h"
#include "llvm/IR/Instructions.h"
#include "llvm/IRReader/IRReader.h"
#include "llvm/Support/SourceMgr.h"
#include "llvm/Support/JSON.h"
#include "llvm/Support/FormatVariadic.h"
#include <algorithm>
using namespace llvm;
int main(int argc, char **argv) {
  LLVMContext C; SMDiagnostic E;
  auto M = parseIRFile(argv[1], E, C);
  if (!M) { E.print(argv[0], errs()); return 1; }
  json::Array Functions;
  for (auto &F : *M) {
    if (F.isDeclaration()) continue;
    int64_t Instructions=0, Allocas=0, FixedBytes=0;
    std::vector<std::pair<int64_t,std::string>> Blocks;
    for (auto &B : F) {
      Instructions+=B.size(); Blocks.emplace_back(B.size(),B.getName().str());
      for (auto &I : B) if (auto *A=dyn_cast<AllocaInst>(&I)) {
        ++Allocas;
        if (auto *N=dyn_cast<ConstantInt>(A->getArraySize()))
          FixedBytes+=N->getZExtValue()*M->getDataLayout().getTypeAllocSize(A->getAllocatedType()).getFixedValue();
      }
    }
    std::sort(Blocks.rbegin(),Blocks.rend());
    json::Array Largest;
    for (size_t i=0;i<std::min(size_t(5),Blocks.size());++i)
      Largest.push_back(json::Object{{"block",Blocks[i].second},{"instructions",Blocks[i].first}});
    Functions.push_back(json::Object{{"function",F.getName().str()},{"instructions",Instructions},{"blocks",int64_t(F.size())},{"allocas",Allocas},{"ir_alloca_bytes",FixedBytes},{"largest_blocks",std::move(Largest)}});
  }
  outs()<<formatv("{0:2}\n",json::Value(std::move(Functions)));
}
