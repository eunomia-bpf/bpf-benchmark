#include "llvm/IRReader/IRReader.h"
#include "llvm/IR/Module.h"
#include "llvm/IR/DebugInfo.h"
#include "llvm/Support/SourceMgr.h"
using namespace llvm;
int main(int argc,char**argv){for(int N=1;N<argc;++N){LLVMContext C;SMDiagnostic E;auto M=parseIRFile(argv[N],E,C);if(!M)return 1;DebugInfoFinder D;D.processModule(*M);outs()<<"input="<<argv[N]<<" debug_types="<<D.type_count()<<" debug_subprograms="<<D.subprogram_count()<<"\n";for(auto&F:*M)if(!F.isDeclaration())outs()<<"function="<<F.getName()<<" subprogram="<<bool(F.getSubprogram())<<"\n";}}
