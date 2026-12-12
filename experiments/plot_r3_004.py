"""Publication-independent figures from exact integer geometry and checked family rows.

Optional plotting dependency: matplotlib3.10.8. Coordinates shown are coefficient
coordinates, not an isotropic Euclidean embedding. No primary rows are added.
"""
import gzip,json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'research/r3-004/figures';OUT.mkdir(exist_ok=True)
rows=[json.loads(l) for l in gzip.decompress((ROOT/'datasets/r3-004/families.jsonl.gz').read_bytes()).splitlines()];byM={r['modulus']:r for r in rows if r['prime_class']}
fig,axes=plt.subplots(1,2,figsize=(10,4.3),layout='constrained')
for ax,(P,p,q) in zip(axes,[(37,2,2),(127,4,4)]):
 r=byM[P];B=2*(p+q);pts=[(u,v) for u in range(-B,B+1) for v in range(-B,B+1) if max(u+v,u-2*v,v-2*u)<=p+2*q and max(-u-v,2*v-u,2*u-v)<=2*p+q]
 ax.scatter([u for u,v in pts],[v for u,v in pts],c=[(u+r['z']*v)%P for u,v in pts],cmap='viridis',s=15)
 ax.axhline(0,c='grey',lw=.5);ax.axvline(0,c='grey',lw=.5);ax.grid(alpha=.15);ax.set(xlabel='integer coefficient u',ylabel='integer coefficient v',title=f'P={P}, p=q={p}: {len(pts)} exact points\n{P} residues covered');ax.set_aspect('equal')
fig.savefig(OUT/'integer-regions.png',dpi=170);plt.close(fig)
fig,axes=plt.subplots(1,3,figsize=(13,4),layout='constrained')
for ax,P in zip(axes[:2],[37,127]):
 r=byM[P];f=r['frontier'];p=list(range(len(f)));ax.step(p,f,where='post',label='exact minimum q',color='#146c94');ax.scatter(p,f,s=15);sp=r['optimal_splits'];ax.scatter([x for x,y in sp],[y for x,y in sp],s=60,c='#e08328',label='minimum-total splits');ax.set(xlabel='positive count p',ylabel='minimum negative count q',title=f'P={P}: T={r["tau_plus"]}, E={r["tau_exists"]}');ax.grid(alpha=.2);ax.legend(fontsize=8)
pr=[r for r in rows if r['prime_class']];axes[2].scatter([r['modulus'] for r in pr],[r['tau_plus']-r['tau_exists'] for r in pr],s=12,c='#146c94',label='all80 prime families');axes[2].set(xlabel='prime modulus P',ylabel='T minus E',title='Finite points; general proof in P04');axes[2].grid(alpha=.2);axes[2].legend(fontsize=8)
fig.savefig(OUT/'frontiers-gap.png',dpi=170);plt.close(fig)
print(json.dumps({'status':'PASS','figures':2,'primary_rows_added':0}))
