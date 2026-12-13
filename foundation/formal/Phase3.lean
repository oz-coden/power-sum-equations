import Std
/- Narrow logical components of T302/T304. Sets of program-generated residues,
   parser validation, enumeration and atomic storage are outside this model. -/
namespace PowerSumSearch

theorem exclude_completion (R : Int → Prop) (c s : Int)
    (notReachable : ¬ R (c - s)) :
    ¬ ∃ r : Int, R r ∧ s + r = c := by
  intro ⟨r, hr, heq⟩
  apply notReachable
  have equal : r = c - s := by omega
  rwa [← equal]

theorem joint_necessary (P Q S : Prop) (hp : S → P) (hq : S → Q) :
    S → P ∧ Q := by
  intro hs
  exact ⟨hp hs, hq hs⟩

theorem disjoint_partition_unique (A B : Int → Prop)
    (disjoint : ∀ x, ¬ (A x ∧ B x)) (x : Int) (ha : A x) : ¬ B x := by
  intro hb
  exact disjoint x ⟨ha, hb⟩

end PowerSumSearch
#print axioms PowerSumSearch.exclude_completion
#print axioms PowerSumSearch.joint_necessary
#print axioms PowerSumSearch.disjoint_partition_unique
