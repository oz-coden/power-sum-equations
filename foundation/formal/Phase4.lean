import Std
/- Finite examples of the ordinary valuation/fiber statements, not a formal
   proof of the general group/valuation/CRT algorithms. -/
namespace PowerSumResidue
 theorem square_zero_mod8 : ((List.range 8).filter (fun x => x^2 % 8 == 0)).length = 2 := by decide
 theorem square_zero_mod9 : ((List.range 9).filter (fun x => x^2 % 9 == 0)).length = 3 := by decide
 theorem square_one_mod9 : ((List.range 9).filter (fun x => x^2 % 9 == 1)).length = 2 := by decide
 theorem early_period_counterexample : 2^1 % 4 ≠ 2^3 % 4 := by decide
theorem mathar_boundary_counterexample :
  (((List.range 8).map (fun x => x^2 % 8)).eraseDups).length ≠
  2 * (((List.range 4).map (fun x => x^2 % 4)).eraseDups).length +
  (((List.range 2).map (fun x => x^2 % 2)).eraseDups).length -
  2 * (((List.range 1).map (fun x => x^2 % 1)).eraseDups).length := by decide
end PowerSumResidue
#print axioms PowerSumResidue.square_zero_mod8
#print axioms PowerSumResidue.square_zero_mod9
#print axioms PowerSumResidue.square_one_mod9
#print axioms PowerSumResidue.early_period_counterexample

#print axioms PowerSumResidue.mathar_boundary_counterexample
