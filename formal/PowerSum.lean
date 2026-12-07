import Std

/- Kernel-checked component lemmas. No theorem here certifies the Python parser,
   all generated certificates, or coverage of a distributed integer search. -/
namespace PowerSum

theorem pow_mod (a m : Int) (n : Nat) :
    a ^ n % m = (a % m) ^ n % m := by
  induction n with
  | zero => rfl
  | succ n ih =>
    simp only [Int.pow_succ, Int.mul_emod, Int.emod_emod]
    rw [ih]

theorem sum_mod (xs : List Int) (m : Int) :
    xs.sum % m = (xs.map (fun z => z % m)).sum % m := by
  induction xs with
  | nil => rfl
  | cons a xs ih =>
    simp only [List.sum_cons, List.map_cons, Int.add_emod, Int.emod_emod]
    rw [ih]

theorem excluded_target (terms : List Int) (c m : Int)
    (h : terms.sum % m ≠ c % m) : terms.sum ≠ c := by
  intro heq
  exact h (congrArg (fun z : Int => z % m) heq)

theorem unit_count (s r m : Nat) (hs : s ≤ 5) (hr : r ≤ 1)
    (hm : 7 ≤ m) (heq : s % m = r % m) (hne : 0 < s + r) :
    s = 1 ∧ r = 1 := by
  rw [Nat.mod_eq_of_lt (by omega), Nat.mod_eq_of_lt (by omega)] at heq
  omega

theorem divisible_power (ell a n : Nat) (h : ell ∣ a) : ell ^ n ∣ a ^ n := by
  rcases h with ⟨t, ht⟩
  refine ⟨t ^ n, ?_⟩
  rw [ht, Nat.mul_pow]

theorem sixth_mod7 : ∀ r : Fin 7,
    r.val ^ 6 % 7 = (if r.val % 7 = 0 then 0 else 1) := by decide

theorem sixth_mod8 : ∀ r : Fin 8,
    r.val ^ 6 % 8 = (if r.val % 2 = 0 then 0 else 1) := by decide

theorem sixth_mod9 : ∀ r : Fin 9,
    r.val ^ 6 % 9 = (if r.val % 3 = 0 then 0 else 1) := by decide

theorem three_cubes_mod9 : ∀ a b c : Fin 9,
    (a.val ^ 3 + b.val ^ 3 + c.val ^ 3) % 9 ≠ 4 := by decide

end PowerSum

#print axioms PowerSum.sum_mod
#print axioms PowerSum.pow_mod
#print axioms PowerSum.excluded_target
#print axioms PowerSum.unit_count
#print axioms PowerSum.divisible_power
#print axioms PowerSum.sixth_mod7
#print axioms PowerSum.sixth_mod8
#print axioms PowerSum.sixth_mod9
#print axioms PowerSum.three_cubes_mod9
