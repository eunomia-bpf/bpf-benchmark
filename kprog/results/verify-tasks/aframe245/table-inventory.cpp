#include "llvm/IRReader/IRReader.h"
#include "llvm/IR/Module.h"
#include "llvm/IR/Instructions.h"
#include "llvm/Analysis/ValueTracking.h"
#include "llvm/Support/SourceMgr.h"
#include <map>
using namespace llvm;
int main(int argc,char**argv){LLVMContext C;SMDiagnostic E;auto M=parseIRFile(argv[1],E,C);if(!M)return 1;
for(auto &F:*M)if(!F.isDeclaration()){
 AllocaInst *Table=nullptr;for(auto &I:F.getEntryBlock())if(I.getName()=="__a64_tag_cells")Table=dyn_cast<AllocaInst>(&I);
 if(!Table)continue;std::map<int64_t,unsigned> Stores,Reads;unsigned Dynamic=0,Escapes=0;
 for(auto &B:F)for(auto &I:B){
  if(auto *G=dyn_cast<GetElementPtrInst>(&I))if(getUnderlyingObject(G)==Table){APInt O(64,0);Dynamic+=!G->accumulateConstantOffset(M->getDataLayout(),O);}
  if(auto *S=dyn_cast<StoreInst>(&I)){
   int64_t O=0;if(GetPointerBaseWithConstantOffset(S->getPointerOperand(),O,M->getDataLayout())==Table){
    Stores[O]++;outs()<<"table_store offset="<<O<<" block="<<B.getName()<<" value=";S->getValueOperand()->printAsOperand(outs(),false);
    int64_t V=0;auto *Base=GetPointerBaseWithConstantOffset(S->getValueOperand(),V,M->getDataLayout());outs()<<" source_base=";Base->printAsOperand(outs(),false);outs()<<" source_offset="<<V<<"\n";
   }if(getUnderlyingObject(S->getValueOperand())==Table && getUnderlyingObject(S->getPointerOperand())!=Table)Escapes++;
  }
  if(auto *L=dyn_cast<LoadInst>(&I)){int64_t O=0;if(GetPointerBaseWithConstantOffset(L->getPointerOperand(),O,M->getDataLayout())==Table)Reads[O]++;}
 }
 outs()<<"table_bytes="<<M->getDataLayout().getTypeAllocSize(Table->getAllocatedType())<<" stored_slots="<<Stores.size()<<" constant_read_slots="<<Reads.size()<<" dynamic_geps="<<Dynamic<<" captures="<<Escapes<<"\n";
}}
