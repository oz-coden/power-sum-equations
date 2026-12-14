"""Check mathematical assumptions, bilingual formulas and saved views."""
import json,re
from itertools import product
from pathlib import Path
from .phase5_inventory import dataset_catalogue
ROOT=Path(__file__).resolve().parents[1]
def require(ok,msg):
    if not ok:raise ValueError(msg)
def load(path):return json.loads((ROOT/path).read_text())
def check_contract(notes,contract):
    require(contract['p']=='prime' and contract['k']=='integer >=1' and contract['e']=='integer >=k+1' and contract['I0']=='1','theorem assumptions')
    require(contract['unique_exception']=={'p':2,'k':2,'e':3,'difference':-1},'exception')
    require(contract['degree_zero_included'] is False and contract['optimal_pairwise_start_claim'] is False and contract['lower_exponent_classification_claim'] is False,'scope flags')
    equations=[]
    for text in notes:
        numbered={}
        for block in re.findall(r'\$\$(.*?)\$\$',text,re.S):
            tag=re.search(r'\\tag\{([1-7])\}',block)
            if tag:
                normal=re.sub(r'\\text\{[^}]*\}','',block)
                normal=re.sub(r'\s+','',normal).replace('.\\tag','\\tag').replace('.\\end','\\end')
                numbered[tag[1]]=normal
        require(set(numbered)==set('1234567'),'bilingual numbered equation coverage')
        equations.append(numbered)
    require(equations[0]==equations[1],'bilingual mathematical formulas differ')

def check_presets(presets,catalogue):
    require(type(presets) is list and presets,'preset count')
    require(len({p['id'] for p in presets})==len(presets),'duplicate preset ID')
    entries={(d['phase'],d['id']):d for d in catalogue}
    for p in presets:
        require(type(p['phase']) is int and p['phase'] in [3,4],'phase type')
        v=p['view'];d=entries.get((p['phase'],v['dataset']));require(d is not None,'unknown dataset')
        for field in ['x','y','z','sort']:require(v[field] in d['fields'],'unknown field')
        require(not v['series'] or v['series'] in d['fields'],'unknown series')
        require(set(v['filters'])<=set(d['fields']),'unknown filter')
        q=v['provenance'];require(q['dataset']==d['id'] and q['dataset_sha256']==d['sha256'] and type(q['rows']) is int and q['rows']==d['rows'] and q['implementation_sha']==d['implementation_sha'] and q['input_hash']==d['input_hash'],'stale provenance')
        from urllib.parse import unquote
        require(p['url'].startswith(f"../analysis/?phase={p['phase']}#") and json.loads(unquote(p['url'].split('#',1)[1]))==v,'link/view mismatch')

def check():
    cat,_,_=dataset_catalogue()
    check_presets(load('research/phase-5/view-presets.json')['presets'],cat)
    note=ROOT/'research/notes/power-residue-recurrence';contract=json.loads((note/'theorem-contract.json').read_text());check_contract([(note/f'note.{lang}.md').read_text() for lang in ['en','ja']],contract)
    valid=[z for z in product(range(9),repeat=4) if (z[0]**3-sum(t**3 for t in z[1:])-4)%9==0]
    require(len(valid)==81 and all(z[0]%3==1 and all(t%3==2 for t in z[1:]) for z in valid),'cubic mod9 handoff')
    return {'status':'PASS','cubic_mod9_admissible':len(valid)}
if __name__=='__main__':print(json.dumps(check(),ensure_ascii=False))
