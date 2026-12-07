#include "llvm/Transforms/Utils/BasicBlockUtils.h"
#include "llvm/Transforms/Utils/Cloning.h"
#include "llvm/Transforms/Utils/Local.h"
#include "llvm/IR/LegacyPassManager.h"
#include "llvm/Transforms/Scalar.h"
#include "llvm/IR/Module.h"
#include "llvm/IR/DebugInfoMetadata.h"
#include "llvm/IR/Instructions.h"
#include "llvm/IRReader/IRReader.h"
#include "llvm/Support/SourceMgr.h"
#include "llvm/Support/raw_ostream.h"
using namespace llvm;
int main(int c,char **v){LLVMContext C;SMDiagnostic E;auto M=parseIRFile(v[1],E,C);if(!M)return 1;
if(c>5){for(unsigned step=0;step<10000;++step){Function *H=nullptr;for(auto &F:*M)if(F.getName().contains(".native_region")){H=&F;break;}if(!H)break;if(H->use_empty()){H->eraseFromParent();continue;}auto *Call=dyn_cast<CallInst>(*H->user_begin());if(!Call)return 2;InlineFunctionInfo Info;if(!InlineFunction(*Call,Info).isSuccess())return 3;}
legacy::PassManager PM;PM.add(createSROAPass());PM.add(createEarlyCSEPass(true));PM.add(createSROAPass());PM.run(*M);for(auto &F:*M)if(!F.isDeclaration())EliminateUnreachableBlocks(F);}
unsigned O[3];for(int i=0;i<3;++i)O[i]=strtoul(v[i+2],nullptr,10);
for(auto &F:*M)for(auto &B:F)for(auto &I:B){auto *L=I.getDebugLoc().get();if(!L||L->getColumn()!=17296)continue;
bool match=true;for(int i=0;i<3;++i){if(!L||L->getLine()!=O[i]){match=false;break;}L=L->getInlinedAt();}
if(match)outs()<<"col="<<I.getDebugLoc()->getColumn()<<" const_first="<<(&I==static_cast<const BasicBlock &>(B).getFirstNonPHI())<<"function="<<F.getName()<<" block="<<B.getName()<<" first="<<(&I==B.getFirstNonPHI())<<" op="<<I.getOpcodeName()<<"\n";
}}
