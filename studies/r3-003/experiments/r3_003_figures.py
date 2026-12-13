"""Derived human-readable tables and exact-count figures, not new primary data."""
import csv,gzip,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 rs=[json.loads(x) for x in gzip.decompress((ROOT/'datasets/r3-003/families.jsonl.gz').read_bytes()).splitlines()];out=ROOT/'datasets/r3-003/family-summary.csv';fields=['record_id','modulus','m','equivalent_degree_count','block','image_count','tau_plus','tau_exists','tau_all','gap','balanced_failures','nondecrease_failures','monotonic_failures']
 with out.open('w') as f:
  w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader()
  for r in rs:w.writerow({'record_id':r['record_id'],'modulus':r['modulus'],'m':r['m'],'equivalent_degree_count':len(r['equivalent_degrees']),'block':r['block'],'image_count':len(r['image']),'tau_plus':r['tau_plus'],'tau_exists':r['tau_exists'],'tau_all':r['tau_all'],'gap':r['tau_plus']-r['tau_exists'],'balanced_failures':len(r['failures']['balanced']),'nondecrease_failures':len(r['failures']['nondecrease']),'monotonic_failures':len(r['failures']['monotonic'])})
 import matplotlib
 matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 r=next(r for r in rs if r['record_id']=='R33F-37-12');fig,axes=plt.subplots(1,2,figsize=(12,4.4),layout='constrained')
 for k in [2,3,4,5]:axes[0].plot(range(k+1),[int(v,16).bit_count() for v in r['sets_before_tau_all'][k]],marker='o',label=f'k={k}')
 axes[0].axhline(37,color='gray',linestyle='--',label='full=37');axes[0].set(xlabel='positive terms p (negative terms k-p)',ylabel='exact reachable residue count',title='m=12, M=37: sign splits');axes[0].legend(ncol=2,fontsize=8)
 fail=[r for r in rs if r['tau_plus']-r['tau_exists']>1];axes[1].scatter([r['modulus'] for r in fail],[r['tau_plus']-r['tau_exists'] for r in fail],s=42,alpha=.65);axes[1].set(xlabel='modulus M',ylabel='exact tau_plus - tau_exists',title='All 29 counterexample representatives');axes[1].set_yticks([2,3,4]);axes[1].grid(alpha=.2)
 p=ROOT/'research/r3-003/figures';p.mkdir(exist_ok=True);fig.savefig(p/'sign-comparison.png',dpi=150,metadata={'Description':'Exact finite data; all29 H08 counterexample representatives, no sample.'});plt.close(fig)
if __name__=='__main__':main()
