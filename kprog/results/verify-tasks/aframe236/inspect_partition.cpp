#include "llvm/IRReader/IRReader.h"
#include "llvm/IR/Module.h"
#include "llvm/IR/Instructions.h"
#include "llvm/IR/DebugInfoMetadata.h"
#include "llvm/Support/SourceMgr.h"
#include "llvm/ADT/SmallPtrSet.h"
using namespace llvm;
int main(int argc,char**argv){LLVMContext C;SMDiagnostic E;auto M=parseIRFile(argv[1],E,C);if(!M)return 1;
SmallVector<Metadata*,128> Work;SmallPtrSet<Metadata*,32> Seen;unsigned Types=0,Subs=0;
for(auto &N:M->named_metadata())for(auto *O:N.operands())Work.push_back(O);
for(auto &F:*M){if(F.getSubprogram())Work.push_back(F.getSubprogram());uint64_t I=0,B=0,A=0;
for(auto &BB:F){++B;for(auto &X:BB){++I;for(auto &O:X.operands())if(auto *V=dyn_cast<MetadataAsValue>(O))Work.push_back(V->getMetadata());if(X.getDebugLoc())Work.push_back(X.getDebugLoc().get());if(auto *Y=dyn_cast<AllocaInst>(&X))A+=M->getDataLayout().getTypeAllocSize(Y->getAllocatedType());}}
if(!F.isDeclaration())outs()<<"function="<<F.getName()<<" blocks="<<B<<" instructions="<<I<<" alloca_bytes="<<A<<" subprogram="<<(F.getSubprogram()!=nullptr)<<"\n";}
for(unsigned N=0;N<Work.size();++N){auto *V=Work[N];if(!V||!Seen.insert(V).second)continue;Types+=isa<DIType>(V);Subs+=isa<DISubprogram>(V);if(auto *Node=dyn_cast<MDNode>(V))for(auto &O:Node->operands())Work.push_back(O.get());}
outs()<<"debug_types="<<Types<<" debug_subprograms="<<Subs<<"\n";}
