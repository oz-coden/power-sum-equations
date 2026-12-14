"""Summarize actual new outcomes, holdouts and reproducible Observatory views."""
import gzip,hashlib,json,math
from collections import Counter,defaultdict
from pathlib import Path
from urllib.parse import quote
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads(p.read_bytes())
def run():
 out=ROOT/'research/r3-001';data=ROOT/'datasets/r3-001';m=read(data/'manifest.json');tables={e['id']:[json.loads(l) for l in gzip.decompress((data/e['path']).read_bytes()).splitlines()] for e in m['datasets']};powers=[r for k,v in tables.items() if k.startswith('power-wide-') for r in v];signed=tables['signed-wide'];sat=tables['saturation-wide'];counts={};examples={};groups=defaultdict(list)
 for b in ['discovery','holdout']:
  rs=[r for r in powers if r['block']==b];counts[b]={'power_rows':len(rs),'uniform_nonpermutation':sum(r['uniform_fibers'] and not r['permutation'] for r in rs),'zero_not_maximum':sum(int(r['fiber_max'])>int(r['zero_fiber']) for r in rs),'even_symmetric':sum(r['m']%2==0 and r['negation_invariant'] for r in rs),'period_minimum_attained':sum(r['period_minimum_attained'] for r in rs),'group_families':len({json.dumps(r['group_family']) for r in rs})}
  for label,predicate in [('uniform_nonpermutation',lambda r:r['uniform_fibers'] and not r['permutation']),('zero_not_maximum',lambda r:int(r['fiber_max'])>int(r['zero_fiber'])),('even_symmetric',lambda r:r['m']%2==0 and r['negation_invariant'])]:examples[label+'_'+b]=[r['record_id'] for r in rs if predicate(r)][:5]
 for r in signed:groups[r['m'],r['modulus'],r['k']].append(r)
 pairs=[]
 for key,rs in groups.items():
  for i,a in enumerate(rs):
   for b in rs[i+1:]:
    if a['m']>0 and a['p']>=a['q'] and b['p']>=b['q'] and a['residue_count']==b['residue_count'] and a['residues']!=b['residues']:pairs.append({'first':a['record_id'],'second':b['record_id'],'m':a['m'],'modulus':a['modulus'],'k':a['k'],'count':a['residue_count'],'first_residues':a['residues'],'second_residues':b['residues'],'block':a['block']})
 gains=sorted([r for r in signed if r['p'] and r['q']],key=lambda r:(-r['gain_over_pure'],r['record_id']));result={'schema_version':'r3-001-findings-1','input_hash':m['input_hash'],'manifest_sha256':hashlib.sha256((data/'manifest.json').read_bytes()).hexdigest(),'counts':counts,'examples':examples,'signed':{'equal_density_different_positive_nonexchange_pairs':len(pairs),'examples':pairs[:8],'maximum_mixed_gain':gains[0]['gain_over_pure'],'maximum_gain_record':gains[0]},'saturation':{'full_positive_threshold_rows':sum(r['m']>0 for r in sat),'zero_degree_non_saturation':sum(r['m']==0 for r in sat),'beyond_window_threshold_rows':sum(r['m']>0 and r['all_splits_threshold_in_window'] is None for r in sat),'largest_positive_threshold':max(r['minimum_positive_terms'] or 0 for r in sat)},'predictions':read(data/'independent-verification.json')['predictions'],'unexplained':{'R3-001-O01':'General mixed-sign cardinality gains outside the symmetric case remain unclassified; finite exact values are saved.','R3-001-O02':'CRT reduces positive saturation to prime powers, but a general sharp prime-power threshold formula is not established here.','limits':'The four preregistered explanations do not classify all additive growth. Later exploratory conjectures are not fresh confirmatory holdout tests.'},'novelty':'unconfirmed; known group/valuation/CRT results are distinguished from the independent P01 sequence-minimality derivation'}
 (out/'findings.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 presets=[]
 def view(ident,label,dataset,filters,x,y,chart='scatter',query='',series='',note=''):
  e=next(e for e in m['datasets'] if e['id']==dataset);rs=tables[dataset];chosen=[r for r in rs if all(str(r.get(k))==str(v) for k,v in filters.items()) and (not query or query.lower() in json.dumps(r,ensure_ascii=False,separators=(',',':')).lower())]
  provenance={'dataset':dataset,'dataset_sha256':e['sha256'],'rows':e['rows'],'implementation_sha':m['implementation_sha'],'input_hash':m['input_hash'],'schema_version':'r3-001-1','specification_version':'r3-001-1','provenance_contract':'explicit row/manifest equality; separate independent arithmetic report'}
  v={'version':'3','dataset':dataset,'provenance':provenance,'filters':filters,'query':query,'cmin':'','cmax':'','chart':chart,'x':x,'y':y,'z':y,'series':series,'scale':'linear','sort':'record_id','descending':False,'selected_record_id':chosen[0]['record_id'] if chosen else None}
  presets.append({'id':ident,'label':label,'note':note,'view':v,'expected_rows':len(chosen),'expected_ids':[r['record_id'] for r in chosen],'url':'../../analysis/r3-001.html#'+quote(json.dumps(v,ensure_ascii=False,separators=(',',':')),safe='')})
 view('period-1024','法1024：像数の過渡と次数変化','power-wide-00',{'modulus':'1024'},'m','residue_count','line',note='全100次数。A=10、λ=256。有限窓だけで全周期を観測したとはしない。最小性はP01の通常証明による。')
 view('fiber-1024','法1024：零fiberと最大fiberの比較','power-wide-00',{'modulus':'1024'},'zero_fiber','fiber_max',series='block',note='各点は次数1条件。原像数は厳密値、軸座標は近似。')
 view('uniform-examples','法1001～1050の一様・非全単射候補','power-wide-00',{},'m','residue_count',query='"uniform_fibers":true',note='指定shard全5000行から一様fiber行を全抽出。全40000行の代表標本とは呼ばない。permutationの別欄を確認する。')
 view('sign-splits','平方・法16：総2項の符号分割','signed-wide',{'m':'2','modulus':'16','k':'2'},'p','residue_count','line',note='p=0,1,2の実集合をrawで比較する。同じ密度と同じ集合は別条件。')
 view('even-symmetric','偶次数でも符号分割が消える例','signed-wide',{'m':'2','modulus':'25','k':'3'},'p','residue_count','line',note='平方・法25では−1が平方。4符号分割の集合そのものが等しい。')
 view('saturation','局所飽和閾値：全正次数family','saturation-wide',{},'modulus','minimum_positive_terms',series='n',query='',note='全120行のうち次数0の12行は閾値null。描画不能として明示し、表・exportに保持。')
 if pairs:
  p=pairs[0];view('equal-density','等密度でも異なる正次数の到達像','signed-wide',{'m':str(p['m']),'modulus':str(p['modulus']),'k':str(p['k'])},'p','residue_count','line',note='rawのresiduesを比較。元record '+p['first']+' / '+p['second'])
 g=gains[0];view('mixed-gain','混合符号の到達像増加が最大の断面','signed-wide',{'m':str(g['m']),'modulus':str(g['modulus']),'k':str(g['k'])},'p','residue_count','line',note='この新規格子内の最大差であり、一般的優位を主張しない。')
 (out/'presets.json').write_text(json.dumps(presets,ensure_ascii=False,indent=2)+'\n')
 # Apply data dictionary descriptions to every field, retaining exact JSON types.
 meanings={'residue_count':'complete finite residue image cardinality, exact decimal','fiber_histogram':'[fiber size, number of residues] pairs; both exact decimal strings','function_period':'Carmichael lambda(M), a proven eventual minimum by P01','eventual_start':'maximum prime exponent A, not an observed window fit','minimum_eventual_image_count':'2^omega(M), valid after the declared transient','period_minimum_attained':'m>=A and image count equals 2^omega(M)','group_family':'canonical prime-primary cyclic factors of unit group; block key','minimum_positive_terms':'exact positive-sum local saturation; null at degree zero','all_splits_threshold_in_window':'first k<=10 at which every sign split is full; null is not reached in this window','best_threshold_in_window':'first k<=10 at which at least one split is full','residues':'full sorted finite residue image, no prefix sampling','image_id':'optional exact image/fiber auxiliary lookup; null means no saved full profile','block':'predeclared unit-group family block; mathematically correlated, not independent samples'}
 json_type=lambda v:'null' if v is None else 'boolean' if type(v) is bool else 'integer' if type(v) is int else 'approximate_float' if type(v) is float else 'string' if type(v) is str else 'array' if type(v) is list else 'object'
 dictionary={e['id']:{k:{'json_types':sorted({json_type(r.get(k)) for r in tables[e['id']]}),'meaning':meanings.get(k,'Exact source field; scope, IDs and finite parameter definitions in README.md')} for k in e['fields']} for e in m['datasets']}
 (out/'data-dictionary.json').write_text(json.dumps(dictionary,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({'counts':counts,'signed_pairs':len(pairs),'max_gain':g['gain_over_pure'],'presets':len(presets)},ensure_ascii=False))
if __name__=='__main__':run()
