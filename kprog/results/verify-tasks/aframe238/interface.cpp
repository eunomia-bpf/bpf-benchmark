#include "llvm/IRReader/IRReader.h"
#include "llvm/IR/Module.h"
#include "llvm/IR/Instructions.h"
#include "llvm/IR/Dominators.h"
#include "llvm/Transforms/Utils/CodeExtractor.h"
#include "llvm/ADT/SetVector.h"
#include "llvm/Support/SourceMgr.h"
using namespace llvm;
int main(int argc,char **argv){LLVMContext C;SMDiagnostic E;auto M=parseIRFile(argv[1],E,C);if(!M)return 1;
for(auto &F:*M){if(F.isDeclaration())continue;DominatorTree DT(F);DT.updateDFSNumbers();BasicBlock *Focus=nullptr;
 for(auto &B:F)if(B.getName().starts_with("do.body2274834")){Focus=&B;break;}
 if(!Focus)continue;
 SmallVector<DomTreeNode*,64> Order;Order.push_back(DT.getRootNode());for(unsigned I=0;I<Order.size();++I)for(auto *N:*Order[I])Order.push_back(N);
 DenseMap<BasicBlock*,uint64_t> Weight;SmallVector<BasicBlock*,64> Native;
 for(auto *N:reverse(Order)){auto *B=N->getBlock();Weight[B]+=B->size();if(auto *P=N->getIDom())Weight[P->getBlock()]+=Weight[B];if(B->getName().starts_with("arm64_l_"))Native.push_back(B);}
 for(auto *N=DT.getNode(Focus);N;N=N->getIDom())outs()<<"ancestor="<<N->getBlock()->getName()<<" instructions="<<Weight[N->getBlock()]<<"\n";
 for(auto *B:Native){if(!DT.dominates(B,Focus))continue;SmallVector<BasicBlock*,64> Ends;Ends.push_back(nullptr);for(auto *End:Native)if(DT.dominates(B,End)&&!DT.dominates(End,Focus))Ends.push_back(End);
 for(auto *End:Ends){SetVector<BasicBlock*> Blocks;Blocks.insert(B);for(unsigned I=0;I<Blocks.size();++I)for(auto *S:successors(Blocks[I]))if(S!=End&&DT.dominates(B,S))Blocks.insert(S);bool Closed=true;for(auto *X:Blocks)if(X!=B)for(auto *P:predecessors(X))if(!Blocks.count(P))Closed=false;
 if(!Closed)continue;CodeExtractor CE(Blocks.getArrayRef(),&DT,false);if(!CE.isEligible())continue;SetVector<Value*> In,Out,A;CE.findInputsOutputs(In,Out,A);uint64_t Bytes=0,Count=0;for(auto *V:In)Bytes+=M->getDataLayout().getTypeAllocSize(V->getType());for(auto *V:Out)Bytes+=M->getDataLayout().getTypeAllocSize(V->getType());for(auto *X:Blocks)Count+=X->size();
 outs()<<"candidate="<<B->getName()<<" exit="<<(End?End->getName():"return")<<" instructions="<<Count<<" input_count="<<In.size()<<" output_count="<<Out.size()<<" boundary_bytes="<<Bytes<<"\n";
 if(Bytes==624 && B->getName().starts_with("arm64_l_4cd8") && End && End->getName().starts_with("arm64_l_4f2c")) {
  for(auto *V:In){outs()<<"input name="<<V->getName()<<" type="<<*V->getType();if(auto *I=dyn_cast<Instruction>(V))outs()<<" opcode="<<I->getOpcodeName()<<" block="<<I->getParent()->getName();outs()<<"\n";}
  for(auto *V:Out){outs()<<"output name="<<V->getName()<<" type="<<*V->getType();if(auto *I=dyn_cast<Instruction>(V))outs()<<" opcode="<<I->getOpcodeName()<<" block="<<I->getParent()->getName();outs()<<"\n";}
 }

 }} } }
