import Std

/- Version 2 component proofs. They do not certify Python or the full map engine.
   zero_extension preserves sums. Empty height/gcd metadata is not represented
   here; it remains undefined, rather than zero, in the research contract. -/
namespace PowerSumV2

def sums (n : Nat) (xs : List Nat) : Nat := (xs.map (fun a => a ^ n)).sum

theorem zero_power (a : Nat) : a ^ 0 = 1 := by rfl

theorem degree_zero_sum (xs : List Nat) : sums 0 xs = xs.length := by
  induction xs with
  | nil => rfl
  | cons a xs ih => simp [sums, List.sum_cons, sums] at *; omega

theorem append_sum (n : Nat) (xs ys : List Nat) :
    sums n (xs ++ ys) = sums n xs + sums n ys := by
  induction xs with
  | nil => simp [sums]
  | cons a xs ih =>
    change a ^ n + sums n (xs ++ ys) = (a ^ n + sums n xs) + sums n ys
    rw [ih, Nat.add_assoc]

theorem zero_extension (n r : Nat) (xs : List Nat) (hn : n ≠ 0) :
    sums n (xs ++ List.replicate r 0) = sums n xs := by
  have hz : ∀ r : Nat, sums n (List.replicate r 0) = 0 := by
    intro r
    induction r with
    | zero => rfl
    | succ r ih =>
      change 0 ^ n + sums n (List.replicate r 0) = 0
      rw [Nat.zero_pow (Nat.pos_of_ne_zero hn), ih]
  rw [append_sum, hz, Nat.add_zero]

theorem degree_map (a d n : Nat) : (a ^ d) ^ n = a ^ (d * n) := by
  exact (Nat.pow_mul a d n).symm

theorem scaling_power (t a n : Nat) : (t * a) ^ n = t ^ n * a ^ n := by
  exact Nat.mul_pow t a n

theorem square_difference_mod4 : ∀ a b : Fin 4,
    (((a.val : Int) ^ 2 - (b.val : Int) ^ 2) % 4) ≠ 2 := by decide

end PowerSumV2

#print axioms PowerSumV2.zero_power
#print axioms PowerSumV2.degree_zero_sum
#print axioms PowerSumV2.append_sum
#print axioms PowerSumV2.zero_extension
#print axioms PowerSumV2.degree_map
#print axioms PowerSumV2.scaling_power
#print axioms PowerSumV2.square_difference_mod4
