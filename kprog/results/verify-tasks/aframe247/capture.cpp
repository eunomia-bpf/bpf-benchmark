#include "llvm/IRReader/IRReader.h"
#include "llvm/IR/Module.h"
#include "llvm/IR/Instructions.h"
#include "llvm/Analysis/ValueTracking.h"
#include "llvm/Support/SourceMgr.h"
#include <map>
using namespace llvm;
int main(int argc,char **argv){LLVMContext C;SMDiagnostic E;auto M=parseIRFile(argv[1],E,C);if(!M)return 1;auto &DL=M->getDataLayout();
for(auto &F:*M)if(F.getName().contains("native_region")&&F.hasOneUse())if(auto*Call=dyn_cast<CallInst>(*F.user_begin()))if(auto*A=dyn_cast<AllocaInst>(Call->getArgOperand(0))){
 outs()<<"helper="<<F.getName()<<" capture_bytes="<<DL.getTypeAllocSize(A->getAllocatedType())<<"\n";
 std::map<int64_t,Value*> Fields;DenseMap<Value*,int64_t> Offsets;
 for(auto &B:*Call->getFunction())for(auto &I:B)if(auto*S=dyn_cast<StoreInst>(&I)){int64_t Off=0;if(GetPointerBaseWithConstantOffset(S->getPointerOperand(),Off,DL)==A){Fields[Off]=S->getValueOperand();Offsets[S->getValueOperand()]=Off;}}
 for(auto [Off,V]:Fields){outs()<<"offset="<<Off<<" bytes="<<DL.getTypeStoreSize(V->getType())<<" value="<<V->getName();if(auto*I=dyn_cast<Instruction>(V)){outs()<<" opcode="<<I->getOpcodeName()<<" inputs=";for(auto &O:I->operands()){auto*V=O.get();if(Offsets.count(V))outs()<<"field:"<<Offsets[V];else if(auto*K=dyn_cast<ConstantInt>(V))outs()<<"const:"<<K->getZExtValue();else if(auto*D=dyn_cast<Instruction>(V))outs()<<D->getOpcodeName()<<":"<<D->getName();else outs()<<"other";outs()<<",";}}outs()<<"\n";}
}}
