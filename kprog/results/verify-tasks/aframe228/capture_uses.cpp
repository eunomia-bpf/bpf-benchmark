#include "llvm/IRReader/IRReader.h"
#include "llvm/IR/Module.h"
#include "llvm/IR/Instructions.h"
#include "llvm/Support/SourceMgr.h"
#include "llvm/ADT/SmallPtrSet.h"
#include <map>
using namespace llvm;
int main(int n,char**v){LLVMContext C;SMDiagnostic E;auto M=parseIRFile(v[1],E,C);if(!M)return 1;auto&DL=M->getDataLayout();for(auto&F:*M)for(auto&B:F)for(auto&I:B)if(auto*A=dyn_cast<AllocaInst>(&I)){auto S=DL.getTypeAllocSize(A->getAllocatedType());if(S<40000)continue;std::map<std::string,unsigned>N;SmallPtrSet<Value*,32>Seen;SmallVector<Value*,32>Q{A};Seen.insert(A);unsigned k=0;while(k<Q.size()){for(auto*U:Q[k++]->users()){auto*J=dyn_cast<Instruction>(U);if(!J)continue;if(auto*G=dyn_cast<GetElementPtrInst>(J)){N["gep"]++;if(Seen.insert(G).second)Q.push_back(G);}else if(auto*L=dyn_cast<LoadInst>(J)){N[L->getType()->isPointerTy()?"load_ptr":"load_scalar"]++;}else if(auto*T=dyn_cast<StoreInst>(J)){N[T->getPointerOperand()==Q[k-1]?"store_into":"store_address"]++;}else if(auto*Call=dyn_cast<CallBase>(J)){N["call:"+(Call->getCalledFunction()?Call->getCalledFunction()->getName().str():"indirect")]++;}else N[J->getOpcodeName()]++;}}outs()<<F.getName()<<" alloca="<<A->getName()<<" bytes="<<S<<" block="<<B.getName();for(auto&[Name,Count]:N)outs()<<" "<<Name<<"="<<Count;outs()<<"\n";}}
