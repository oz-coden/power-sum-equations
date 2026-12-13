#!/usr/bin/env python3
"""Optional SMT cross-check of the exact unit-count implication (not a Lean proof)."""
import json
import z3

reports=[]
for modulus in [7,8,9]:
    left=z3.Int('left');right=z3.Int('right')
    solver=z3.Solver();solver.set(timeout=10000)
    solver.add(left>=0,left<=5,right>=0,right<=1,(left-right)%modulus==0,left+right>0)
    solver.add(z3.Not(z3.And(left==1,right==1)))
    status=solver.check()
    if status!=z3.unsat: raise RuntimeError('Unit-count implication not proved in the SMT model')
    reports.append({'modulus':modulus,'negation':str(status)})
print(json.dumps({'status':'PASS','z3_version':z3.get_version_string(),'results':reports,
                  'scope':'integer unit-count model; solver result, no independent proof replay'}))
