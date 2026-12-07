#include "llvm/IRReader/IRReader.h"
#include "llvm/IR/LLVMContext.h"
#include "llvm/IR/Module.h"
#include "llvm/IR/Instructions.h"
#include "llvm/IR/DebugInfoMetadata.h"
#include "llvm/Support/SourceMgr.h"
#include "llvm/Support/raw_ostream.h"
#include <vector>
#include <algorithm>
#include <set>
using namespace llvm;
int main(int argc,char**argv){LLVMContext C;SMDiagnostic E;auto M=parseIRFile(argv[1],E,C);if(!M){E.print(argv[0],errs());return 1;}auto &DL=M->getDataLayout();
for(auto &F:*M){if(F.isDeclaration())continue;uint64_t NI=0;std::vector<std::pair<uint64_t,AllocaInst*>>A;
for(auto &B:F)for(auto&I:B){++NI;if(auto*P=dyn_cast<AllocaInst>(&I))if(auto*N=dyn_cast<ConstantInt>(P->getArraySize()))A.push_back({DL.getTypeAllocSize(P->getAllocatedType())*N->getZExtValue(),P});}
outs()<<"signature\t";F.getFunctionType()->print(outs());outs()<<"\n";outs()<<"function\t"<<F.getName()<<"\tinstructions\t"<<NI<<"\tallocas\t"<<A.size()<<"\n";
if(auto*S=F.getSubprogram()){outs()<<"debug\t"<<S->getName()<<"\tlinkage\t"<<S->getLinkageName()<<"\ttype_elements\t"<<(S->getType()?S->getType()->getTypeArray().size():0)<<"\n";}
std::sort(A.begin(),A.end(),[](auto&a,auto&b){return a.first>b.first;});for(unsigned j=0;j<std::min<size_t>(A.size(),8);++j){auto [Bytes,P]=A[j];std::set<const BasicBlock*>Blocks;std::set<const Value*>Seen;std::vector<const Value*>Q{P};unsigned Loads=0,Stores=0,Calls=0,Other=0;
for(unsigned i=0;i<Q.size();++i){auto*V=Q[i];if(!Seen.insert(V).second)continue;for(auto*U:V->users()){if(auto*I=dyn_cast<Instruction>(U))Blocks.insert(I->getParent());if(isa<GetElementPtrInst>(U)||isa<BitCastInst>(U)||isa<PHINode>(U)||isa<SelectInst>(U))Q.push_back(U);else if(isa<LoadInst>(U))++Loads;else if(isa<StoreInst>(U))++Stores;else if(auto*Call=dyn_cast<CallBase>(U)){++Calls;outs()<<"call_user\t";P->printAsOperand(outs(),false);outs()<<"\t"<<(Call->getCalledFunction()?Call->getCalledFunction()->getName():"indirect")<<"\n";}else ++Other;}}
outs()<<"object\t";P->printAsOperand(outs(),false);outs()<<"\tbytes\t"<<Bytes<<"\tblocks\t"<<Blocks.size()<<"\tloads\t"<<Loads<<"\tstores\t"<<Stores<<"\tcalls\t"<<Calls<<"\tother\t"<<Other<<"\n";}}
}
