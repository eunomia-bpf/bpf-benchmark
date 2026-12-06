
#include "clang/Frontend/FrontendPluginRegistry.h"
#include "clang/Frontend/CompilerInstance.h"
#include "clang/AST/ASTConsumer.h"
#include "clang/AST/ASTContext.h"
#include "clang/AST/Decl.h"
#include "clang/AST/Stmt.h"
#include <fstream>
using namespace clang;
static void rss(){std::ifstream f("/proc/self/status");std::string s;while(std::getline(f,s))if(s.rfind("VmRSS:",0)==0)llvm::errs()<<s<<"\n";}
class Count:public ASTConsumer{public:bool HandleTopLevelDecl(DeclGroupRef g)override{for(auto*d:g)if(auto*f=dyn_cast<FunctionDecl>(d))if(f->hasBody()){
 uint64_t nodes=0,vars=0; std::vector<const Stmt*> q{f->getBody()};while(!q.empty()){auto*s=q.back();q.pop_back();if(!s)continue;++nodes;if(auto*ds=dyn_cast<DeclStmt>(s))for(auto*d:ds->decls())if(isa<VarDecl>(d))++vars;for(auto*c:s->children())q.push_back(c);}
 if(nodes>10000){auto &c=f->getASTContext();llvm::errs()<<"AST_COUNT "<<f->getNameAsString()<<" locals="<<vars<<" statements="<<nodes<<" ast_bytes="<<c.getASTAllocatedMemory()<<" side_bytes="<<c.getSideTableAllocatedMemory()<<" source_bytes="<<c.getSourceManager().getDataStructureSizes()<<"\n";rss();}
 }return true;}};
class Action:public PluginASTAction{std::unique_ptr<ASTConsumer>CreateASTConsumer(CompilerInstance&,llvm::StringRef)override{return std::make_unique<Count>();}bool ParseArgs(const CompilerInstance&,const std::vector<std::string>&)override{return true;}ActionType getActionType()override{return AddBeforeMainAction;}};
static FrontendPluginRegistry::Add<Action> X("count-entry","Count generated locals");
