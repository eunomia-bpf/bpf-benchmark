#include "llvm/IRReader/IRReader.h"
#include "llvm/IR/Module.h"
#include "llvm/IR/Constants.h"
#include "llvm/IR/Instructions.h"
#include "llvm/Support/SourceMgr.h"
#include <map>
using namespace llvm;
int main(int argc,char**argv){LLVMContext C;SMDiagnostic E;auto M=parseIRFile(argv[1],E,C);if(!M)return 1;
for(auto&F:*M)if(F.getName().contains("native_region")){outs()<<"helper="<<F.getName()<<"\n";for(auto&B:F)for(auto&I:B)if(auto*L=dyn_cast<LoadInst>(&I))if(L->getType()->isPointerTy()){
Value*P=L->getPointerOperand();unsigned N=0;if(auto*G=dyn_cast<GetElementPtrInst>(P)){if(G->getPointerOperand()!=F.getArg(0))continue;auto*K=dyn_cast<ConstantInt>(G->idx_end()[-1]);if(!K)continue;N=K->getZExtValue();}else if(P!=F.getArg(0))continue;
std::map<std::string,unsigned> Uses;for(auto*U:L->users())++Uses[cast<Instruction>(U)->getOpcodeName()];outs()<<"field="<<N;for(auto&[K,V]:Uses)outs()<<" "<<K<<"="<<V;outs()<<"\n";}}
for(auto&F:*M)if(!F.getName().contains("native_region"))for(auto&B:F)for(auto&I:B)if(auto*A=dyn_cast<AllocaInst>(&I)){std::map<std::string,unsigned> Uses;for(auto*U:A->users())if(auto*S=dyn_cast<StoreInst>(U))++Uses[S->getValueOperand()==A?"escape_store":"store"];else ++Uses[cast<Instruction>(U)->getOpcodeName()];outs()<<"allocation="<<A->getName()<<" bytes="<<M->getDataLayout().getTypeAllocSize(A->getAllocatedType())<<" type_id="<<A->getAllocatedType()->getTypeID();for(auto&[K,V]:Uses)outs()<<" "<<K<<"="<<V;outs()<<"\n";}
for(auto&F:*M)for(auto&B:F)for(auto&I:B)if(auto*A=dyn_cast<AllocaInst>(&I))if(isa<StructType>(A->getAllocatedType())){
 outs()<<"capture_function="<<F.getName()<<" bytes="<<M->getDataLayout().getTypeAllocSize(A->getAllocatedType())<<"\n";
 for(auto*U:A->users())if(auto*G=dyn_cast<GetElementPtrInst>(U))for(auto*V:G->users())if(auto*S=dyn_cast<StoreInst>(V)){
 outs()<<"capture_field=";G->idx_end()[-1]->printAsOperand(outs(),false);outs()<<" value=";S->getValueOperand()->printAsOperand(outs(),false);outs()<<" opcode="<<S->getOpcodeName()<<"\n";
 }}
}
