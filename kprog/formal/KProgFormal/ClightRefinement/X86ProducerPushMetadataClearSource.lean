import KProgFormal.ClightRefinement.X86ProducerPushMetadataSource

noncomputable section
namespace KProgFormal.ClightRefinement.X86ProducerPushMetadataClearSource

private def primitives : CC.Stmt → List CC.Stmt
  | .Ssequence first rest => primitives first ++ primitives rest
  | .Sloop body _ => primitives body
  | .Sbreak => []
  | other => [other]
private def commands : List CC.Stmt := primitives (X86ProducerPushMetadataSource.clear 5)
private theorem eight : commands.length = 8 := rfl
def command (i : Fin 8) : CC.Stmt := commands[i.val]'(by rw [eight]; exact i.isLt)

def tagRead : CC.Stmt := command 0
def wordRead : CC.Stmt := command 1
def maskWord : CC.Stmt := command 2
def insertZero : CC.Stmt := command 3
def tagWriteRead : CC.Stmt := command 4
def tagStore : CC.Stmt := command 5
def pointerRead : CC.Stmt := command 6
def pointerStore : CC.Stmt := command 7

def wordBody : CC.Stmt := .Ssequence (.Ssequence tagRead wordRead)
  (.Ssequence maskWord (.Ssequence insertZero (.Ssequence tagWriteRead tagStore)))
def body : CC.Stmt := .Ssequence (.Sloop wordBody .Sbreak) (.Ssequence pointerRead pointerStore)
def headerType : CC.Ty := X86ProducerHeaderSource.headerType
def valueType : CC.Ty := .Tstruct X86_program_profile_bpf._x86_sim_inline_value CC.noattr
def wordType : CC.Ty := CC.tptr CC.tulong
def pointerType : CC.Ty := CC.tptr (CC.tvolatile (CC.tptr CC.tvoid))
def binding : CC.Expr := .Ederef
  (.Etempvar X86_program_profile_bpf.___x86_bind (CC.tptr headerType)) headerType

def field (name : CC.Ident) (ty : CC.Ty) : CC.Expr := .Efield (.Ederef
  (.Ebinop .Oadd (.Efield binding X86_program_profile_bpf._values (CC.tarray valueType 6))
    (.Econst_int (CC.Integers.Int.repr 5) CC.tint) (CC.tptr valueType)) valueType) name ty

def tagExpression : CC.Expr := .Efield binding X86_program_profile_bpf._tagw wordType
def pointerExpression : CC.Expr := field X86_program_profile_bpf._pointer pointerType
def wordCell (id : CC.Ident) : CC.Expr := .Ederef
  (.Ebinop .Oadd (.Etempvar id wordType)
    (.Ebinop .Oshr (.Econst_int (CC.Integers.Int.repr 5) CC.tint)
      (.Econst_int (CC.Integers.Int.repr 4) CC.tint) CC.tint) wordType) CC.tulong

/-- Both original loops and all eight primitive commands are preserved. -/
theorem source : X86ProducerPushMetadataSource.clear 5 = .Sloop body .Sbreak ∧
    body = .Ssequence (.Sloop wordBody .Sbreak) (.Ssequence pointerRead pointerStore) := ⟨rfl,rfl⟩

theorem reads : tagRead = .Sset X86_program_profile_bpf._t'276 tagExpression ∧
    pointerRead = .Sset X86_program_profile_bpf._t'274 pointerExpression ∧
    tagWriteRead = .Sset X86_program_profile_bpf._t'275 tagExpression ∧
    pointerExpression = field X86_program_profile_bpf._pointer pointerType := ⟨rfl,rfl,rfl,rfl⟩

theorem word_read : wordRead = .Sset X86_program_profile_bpf.___x86_nb_w__5
    (wordCell X86_program_profile_bpf._t'276) := rfl

theorem stores : tagStore = .Sassign (wordCell X86_program_profile_bpf._t'275)
      (.Etempvar X86_program_profile_bpf.___x86_nb_w__5 CC.tulong) ∧
    pointerStore = .Sbuiltin none (.EF_vstore .Mint64) [pointerType,CC.tvolatile (CC.tptr CC.tvoid)]
      [.Eaddrof (.Ederef (.Etempvar X86_program_profile_bpf._t'274 pointerType)
        (CC.tvolatile (CC.tptr CC.tvoid))) pointerType,.Econst_int (CC.Integers.Int.repr 0) CC.tint] := ⟨rfl,rfl⟩

end KProgFormal.ClightRefinement.X86ProducerPushMetadataClearSource
