#include "llvm/IR/IRBuilder.h"
#include "llvm/IR/DIBuilder.h"
#include "llvm/IR/Module.h"
#include "llvm/BinaryFormat/Dwarf.h"
#include <cassert>
using namespace llvm;
static bool matchesRegionOrigin(const BasicBlock &B, ArrayRef<unsigned> Origin) {
  if (Origin.size() != 4) return false;
  const auto *I = B.getFirstNonPHI();
  const DILocation *L = I ? I->getDebugLoc().get() : nullptr;
  if (!L || L->getColumn() != Origin[3]) return false;
  for (unsigned N = 0; N < 3; ++N) {
    if (!L || L->getLine() != Origin[N]) return false;
    L = L->getInlinedAt();
  }
  return true;
}

int main() {
 LLVMContext C; Module M("origin", C); DIBuilder D(M);
 auto *File=D.createFile("fixture.c", "/");
 D.createCompileUnit(dwarf::DW_LANG_C, File, "", false, "", 0);
 auto *Ty=D.createSubroutineType(D.getOrCreateTypeArray({}));
 auto *S=D.createFunction(File,"f","f",File,1,Ty,1,DINode::FlagZero,DISubprogram::SPFlagDefinition);
 auto *F=Function::Create(FunctionType::get(Type::getVoidTy(C),false),GlobalValue::ExternalLinkage,"f",M);
 auto *B=BasicBlock::Create(C,"old.numbered.block",F); IRBuilder<> IR(B); auto *I=IR.CreateRetVoid();
 auto *Outer=DILocation::get(C,33042,1,S);
 auto *Middle=DILocation::get(C,71196,1,S,Outer);
 I->setDebugLoc(DILocation::get(C,109271,17296,S,Middle));
 unsigned O[]={109271,71196,33042,17296};
 assert(matchesRegionOrigin(*B,O)); B->setName("new.numbered.block"); assert(matchesRegionOrigin(*B,O));
 O[1]++; assert(!matchesRegionOrigin(*B,O)); O[1]--;
 I->setDebugLoc(DILocation::get(C,109271,17296,S)); assert(!matchesRegionOrigin(*B,O));
 D.finalize();
}
