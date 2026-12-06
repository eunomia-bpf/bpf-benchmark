#include "llvm/IRReader/IRReader.h"
#include "llvm/IR/Module.h"
#include "llvm/IR/Instructions.h"
#include "llvm/Support/SourceMgr.h"
#include "llvm/ADT/SmallPtrSet.h"
using namespace llvm;
int main(int argc,char**argv){LLVMContext C;SMDiagnostic E;auto M=parseIRFile(argv[1],E,C);if(!M)return 1;auto&DL=M->getDataLayout();for(auto&F:*M)if(F.getName().contains("native_region")&&F.hasOneUse()){
auto*Call=cast<CallInst>(*F.user_begin());auto*State=cast<AllocaInst>(Call->getArgOperand(0));
for(bool Caller:{true,false}){Value*Root=Caller?cast<Value>(State):cast<Value>(F.getArg(0));SmallVector<std::pair<Value*,int64_t>,32> Work{{Root,0}};DenseMap<Value*,int64_t> Offsets;SmallVector<Instruction*,16>Merges;unsigned Access=0;
for(unsigned N=0;N<Work.size();++N){auto[V,Off]=Work[N];if(Offsets.count(V)){if(Offsets[V]!=Off)outs()<<"different offset merge="<<V->getName()<<"\n";continue;}Offsets[V]=Off;
for(auto*U:V->users()){if(Caller&&U==Call&&V==Root)continue;if(auto*G=dyn_cast<GetElementPtrInst>(U)){APInt D(DL.getIndexTypeSizeInBits(G->getType()),0);if(!G->accumulateConstantOffset(DL,D)){outs()<<"dynamic projection="<<G->getName()<<"\n";continue;}Work.emplace_back(G,Off+D.getSExtValue());}
else if(isa<PHINode>(U)||isa<SelectInst>(U)){Work.emplace_back(cast<Value>(U),Off);Merges.push_back(cast<Instruction>(U));}
else if(isa<LoadInst>(U)||isa<StoreInst>(U))++Access;
else outs()<<"unsupported opcode="<<cast<Instruction>(U)->getOpcodeName()<<" name="<<U->getName()<<"\n";
}}
outs()<<"caller="<<Caller<<" addresses="<<Offsets.size()<<" accesses="<<Access<<" merges="<<Merges.size()<<"\n";
for(auto*I:Merges)for(auto&O:I->operands())if(O->getType()->isPointerTy()&&(!Offsets.count(O)||Offsets[O]!=Offsets[I]))outs()<<"retained merge="<<I->getName()<<" block="<<I->getParent()->getName()<<" expected_offset="<<Offsets[I]<<" input="<<O->getName()<<" input_known="<<Offsets.count(O)<<"\n";
}}}
