#include "llvm/IRReader/IRReader.h"
#include "llvm/IR/Module.h"
#include "llvm/IR/Instructions.h"
#include "llvm/Analysis/ValueTracking.h"
#include "llvm/Support/SourceMgr.h"
#include <map>
using namespace llvm;
int main(int n,char**v){LLVMContext C;SMDiagnostic E;auto M=parseIRFile(v[1],E,C);if(!M)return 1;for(auto&F:*M)for(auto&B:F)for(auto&I:B)if(auto*A=dyn_cast<AllocaInst>(&I)){if(M->getDataLayout().getTypeAllocSize(A->getAllocatedType())<40000)continue;std::map<std::string,unsigned>N;unsigned Samples=0;for(auto*U:A->users())if(auto*G=dyn_cast<GetElementPtrInst>(U))for(auto*UU:G->users())if(auto*S=dyn_cast<StoreInst>(UU)){if(S->getPointerOperand()!=G)continue;auto*V=getUnderlyingObject(S->getValueOperand());std::string K;if(auto*R=dyn_cast<AllocaInst>(V)){K="alloca:"+R->getName().str();auto dot=K.find_first_of("0123456789");if(dot!=std::string::npos)K.resize(dot);if(Samples++<6){outs()<<"sample="<<R->getName()<<" uses="<<R->getNumUses()<<" bytes="<<M->getDataLayout().getTypeAllocSize(R->getAllocatedType())<<"\n";}}else if(isa<Argument>(V))K="argument";else if(auto*J=dyn_cast<Instruction>(V))K=J->getOpcodeName();else K="other";N[K]++;}outs()<<"capture="<<A->getName()<<" bytes="<<M->getDataLayout().getTypeAllocSize(A->getAllocatedType());for(auto&[K,V]:N)outs()<<" "<<K<<"="<<V;outs()<<"\n";}}
