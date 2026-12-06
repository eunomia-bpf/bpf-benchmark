#include <llvm/IRReader/IRReader.h>
#include <llvm/IR/Module.h>
#include <llvm/IR/Instructions.h>
#include <llvm/IR/IntrinsicInst.h>
#include <llvm/Support/SourceMgr.h>
#include <llvm/Support/JSON.h>
#include <llvm/Support/FormatVariadic.h>
#include <map>
using namespace llvm;
struct Group {int count=0, used=0;uint64_t first=0;unsigned line=0;std::string instruction;};
int main(int argc,char **argv) {
 if(argc!=2)return 2;LLVMContext C;SMDiagnostic E;auto M=parseIRFile(argv[1],E,C);if(!M){E.print(argv[0],errs());return 1;}
 auto *F=M->getFunction("trusted_arm64_arm64_sim_xdp");if(!F)return 3;
 std::map<AllocaInst*,DILocalVariable*> names;
 for(auto &B:*F)for(auto &I:B)if(auto *D=dyn_cast<DbgDeclareInst>(&I))if(auto *A=dyn_cast<AllocaInst>(D->getAddress()->stripPointerCasts()))names[A]=D->getVariable();
 std::map<std::string,Group> groups;uint64_t ordinal=0,total=0;
 for(auto &B:*F)for(auto &I:B){++ordinal;if(auto *A=dyn_cast<AllocaInst>(&I)){
  ++total;auto *V=names[A];std::string name=V?V->getName().str():"<temporary>";auto &G=groups[name];
  if(G.count++==0){G.first=ordinal;G.line=V?V->getLine():0;raw_string_ostream O(G.instruction);A->print(O);}
  bool used=false;for(auto *U:A->users()){
   if(auto *II=dyn_cast<IntrinsicInst>(U)){auto id=II->getIntrinsicID();if(id==Intrinsic::lifetime_start||id==Intrinsic::lifetime_end||isa<DbgInfoIntrinsic>(II))continue;}
   used=true;
  }G.used+=used;
 }}
 json::Array rows;for(auto &[N,G]:groups)rows.push_back(json::Object{{"name",N},{"count",G.count},{"used",G.used},{"first_instruction",(int64_t)G.first},{"line",G.line},{"instruction",G.instruction}});
 outs()<<formatv("{0:2}\n",json::Value(json::Object{{"allocations",(int64_t)total},{"instructions",(int64_t)ordinal},{"origins",std::move(rows)}}));
}
