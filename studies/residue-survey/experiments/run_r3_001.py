"""Run calibration and allocated experiment under a joint 60-second wall budget."""
import json,subprocess,sys,tempfile,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 started=time.perf_counter();out=ROOT/'datasets/r3-001';out.mkdir(exist_ok=True,parents=True);measurements=[]
 def run(args):
  left=60-(time.perf_counter()-started)
  if left<=0:raise TimeoutError('joint resource budget exhausted')
  t=time.perf_counter();p=subprocess.run([sys.executable,*args],cwd=ROOT,capture_output=True,text=True,timeout=left)
  if p.returncode:print(p.stderr,file=sys.stderr);p.check_returncode()
  result=json.loads(p.stdout);measurements.append({'command':args,'wall_seconds':time.perf_counter()-t,'result':result});return result
 with tempfile.TemporaryDirectory(prefix='r3-001-calibration-') as td:
  p=Path(td);a=run(['experiments/r3_001.py','--pilot','--output',str(p)]);b=run(['verification/r3_001_checker.py','--data',str(p),'--seconds','55'])
  pilot_seconds=sum(x['wall_seconds'] for x in measurements);projection=pilot_seconds*40*1.5+8
  calibration={'conditions':1000,'generation':a['generation'],'independent_check':b,'active_wall_seconds':pilot_seconds,'projected_main_seconds_with_1_5_margin_plus_signed_reserve':projection,'gate_seconds':55,'plan_source_sha':subprocess.check_output(['git','rev-parse','HEAD:experiments/r3_001-spec.json'],cwd=ROOT,text=True).strip()}
  if projection>55:
   # Persist the completed pilot as an explicitly partial result, not a full rectangle.
   import shutil
   for f in p.iterdir():shutil.copyfile(f,out/f.name)
   calibration['decision']='pilot_only_projection_exceeds_budget';(out/'calibration.json').write_text(json.dumps(calibration,indent=2)+'\n');print(json.dumps(calibration));return
  calibration['decision']='execute_predeclared_48040_row_allocation';(out/'calibration.json').write_text(json.dumps(calibration,indent=2)+'\n')
 run(['experiments/r3_001.py','--output',str(out)])
 left=60-(time.perf_counter()-started)
 check=run(['verification/r3_001_checker.py','--data',str(out),'--seconds',str(left-0.1),'--output',str(out/'independent-verification.json')])
 result={'status':'PASS','joint_wall_seconds':time.perf_counter()-started,'seconds_limit':60,'measurements':measurements,'calibration':calibration,'full_allocated_independent_coverage':True,'total_rows':check['total_rows']}
 if result['joint_wall_seconds']>60:raise TimeoutError('joint budget exceeded')
 # Transient calibration paths are not permanent generation identities.
 for entry in result['measurements']:
  entry['command']=[v.replace(td,'<calibration>') for v in entry['command']]
 (out/'execution.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':'PASS','rows':check['total_rows'],'joint_wall_seconds':result['joint_wall_seconds']}))
if __name__=='__main__':main()
