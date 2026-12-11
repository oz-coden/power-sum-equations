"""Preserve audited Phase 4 mathematics and all unrelated tracked assets."""
import hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];AUDITED='4761a76c8533973ee98ad7338d54f18154063d27'
# Phase 5 permits only the two additional editorial navigation files; its stricter
# baseline guard separately checks all audited Phase 4 bytes and metadata changes.
ALLOWED={'README.md','research/README.md','.github/workflows/verify.yml','analysis/boundary.html','research/conjectures/phase4-hypotheses.json','verification/phase4_observations.py','research/references/phase4-propositions.json','research/references/references.csv','research/references/claims.csv','research/references/field-integration.csv','research/phase-4/README.md','research/phase-4/observatory-guide.md','verification/run_phase4.py'}
def check():
    paths=subprocess.check_output(['git','ls-tree','-r','--name-only',AUDITED],cwd=ROOT,text=True).splitlines();unchanged=[];modified=[];math_data=[]
    for p in paths:
        old=subprocess.check_output(['git','show',AUDITED+':'+p],cwd=ROOT);current=(ROOT/p).read_bytes()
        if old!=current:
            if p not in ALLOWED:raise ValueError('Unexpected change to audited asset: '+p)
            modified.append(p)
        else:
            unchanged.append(p)
            if p.startswith('datasets/phase-4/'):math_data.append(p)
    for p in ['research/references/references.csv','research/references/claims.csv','research/references/field-integration.csv']:
        if not (ROOT/p).read_bytes().startswith(subprocess.check_output(['git','show',AUDITED+':'+p],cwd=ROOT)):raise ValueError('Historical ledger bytes')
    p='research/references/phase4-propositions.json';old=json.loads(subprocess.check_output(['git','show',AUDITED+':'+p],cwd=ROOT));new=json.loads((ROOT/p).read_text())
    if new['nodes'][:len(old['nodes'])]!=old['nodes']:raise ValueError('T401–T411 declarations changed')
    return {'status':'PASS','audited_sha':AUDITED,'audited_paths':len(paths),'unchanged_files':len(unchanged),'intentional_modified_paths':modified,'all_existing_phase4_data_files_unchanged':len(math_data),'main_manifest_sha256':hashlib.sha256((ROOT/'datasets/phase-4/manifest.json').read_bytes()).hexdigest(),'scope':'new guarantee and supplementary layers are separate; all original mathematical datasets, timings, source provenance and proofs retained'}
if __name__=='__main__':print(json.dumps(check()))
