import KProgFormal.ClightRefinement.X86ProducerPushMetadataSource

noncomputable section
namespace KProgFormal.ClightRefinement.X86ProducerPushMetadataClearSource

private def primitives : CC.Stmt → List CC.Stmt
  | .Ssequence first rest => primitives first ++ primitives rest
  | .Sloop body _ => primitives body
  | .Sbreak => []
  | other => [other]
private def commands : List CC.Stmt := primitives (X86ProducerPushMetadataSource.clear 5)
private theorem nine : commands.length = 9 := rfl
def command (i : Fin 9) : CC.Stmt := commands[i.val]'(by rw [nine]; exact i.isLt)

def tagRead : CC.Stmt := command 0
def wordRead : CC.Stmt := command 1
def copyWord : CC.Stmt := command 2
def maskWord : CC.Stmt := command 3
def insertZero : CC.Stmt := command 4
def tagWriteRead : CC.Stmt := command 5
def tagStore : CC.Stmt := command 6
def pointerRead : CC.Stmt := command 7
def pointerStore : CC.Stmt := command 8

def wordBody : CC.Stmt := .Ssequence (.Ssequence (.Ssequence tagRead wordRead) copyWord)
  (.Ssequence maskWord (.Ssequence insertZero (.Ssequence tagWriteRead tagStore)))
def body : CC.Stmt := .Ssequence (.Sloop wordBody .Sbreak) (.Ssequence pointerRead pointerStore)
def headerType : CC.Ty := X86ProducerHeaderSource.headerType
def valueType : CC.Ty := .Tstruct X86_program_profile_bpf._x86_sim_inline_value CC.noattr
def wordType : CC.Ty := CC.tptr (CC.tvolatile CC.tulong)
def pointerType : CC.Ty := CC.tptr (CC.tvolatile (CC.tptr CC.tvoid))
def binding : CC.Expr := .Ederef
  (.Etempvar X86_program_profile_bpf.___x86_bind (CC.tptr headerType)) headerType

def field (name : CC.Ident) (ty : CC.Ty) : CC.Expr := .Efield (.Ederef
  (.Ebinop .Oadd (.Efield binding X86_program_profile_bpf._values (CC.tarray valueType 6))
    (.Econst_int (CC.Integers.Int.repr 5) CC.tint) (CC.tptr valueType)) valueType) name ty

def tagExpression : CC.Expr := .Efield binding X86_program_profile_bpf._tagw wordType
def pointerExpression : CC.Expr := field X86_program_profile_bpf._pointer pointerType
def wordAddress (id : CC.Ident) : CC.Expr := .Eaddrof (.Ederef
  (.Ebinop .Oadd (.Etempvar id wordType)
    (.Ebinop .Oshr (.Econst_int (CC.Integers.Int.repr 5) CC.tint)
      (.Econst_int (CC.Integers.Int.repr 4) CC.tint) CC.tint) wordType)
  (CC.tvolatile CC.tulong)) wordType

/-- Both original loops and all nine primitive commands are preserved. -/
theorem source : X86ProducerPushMetadataSource.clear 5 = .Sloop body .Sbreak ∧
    body = .Ssequence (.Sloop wordBody .Sbreak) (.Ssequence pointerRead pointerStore) := ⟨rfl,rfl⟩

theorem reads : tagRead = .Sset X86_program_profile_bpf._t'236 tagExpression ∧
    pointerRead = .Sset X86_program_profile_bpf._t'234 pointerExpression ∧
    tagWriteRead = .Sset X86_program_profile_bpf._t'235 tagExpression ∧
    pointerExpression = field X86_program_profile_bpf._pointer pointerType := ⟨rfl,rfl,rfl,rfl⟩

theorem word_read : wordRead = .Sbuiltin (some X86_program_profile_bpf._t'23)
    (.EF_vload .Mint64) [wordType] [wordAddress X86_program_profile_bpf._t'236] := rfl

theorem stores : tagStore = .Sbuiltin none (.EF_vstore .Mint64) [wordType,CC.tvolatile CC.tulong]
      [wordAddress X86_program_profile_bpf._t'235,.Etempvar X86_program_profile_bpf.___x86_nb_w__5 CC.tulong] ∧
    pointerStore = .Sbuiltin none (.EF_vstore .Mint64) [pointerType,CC.tvolatile (CC.tptr CC.tvoid)]
      [.Eaddrof (.Ederef (.Etempvar X86_program_profile_bpf._t'234 pointerType)
        (CC.tvolatile (CC.tptr CC.tvoid))) pointerType,.Econst_int (CC.Integers.Int.repr 0) CC.tint] := ⟨rfl,rfl⟩

end KProgFormal.ClightRefinement.X86ProducerPushMetadataClearSource
