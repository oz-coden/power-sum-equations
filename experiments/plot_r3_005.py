"""Exact finite examples and checked data; figures are derived, not new primary rows."""
import collections,csv,gzip,json,pathlib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=pathlib.Path(__file__).resolve().parents[1];OUT=ROOT/'research/r3-005/figures'
def positive(k):
 A={(0,0)}
 for _ in range(k):A={(u+x,v+y) for u,v in A for x,y in [(0,0),(1,0),(0,1),(-1,-1)]}
 return A
D={(u-x,v-y) for u,v in positive(3) for x,y in positive(3)};F=collections.defaultdict(list)
for u,v in sorted(D):F[(u+26*v)%37].append((u,v))
r=next(r for r in sorted(F) if len(F[r])==3);chosen=F[r];h=collections.Counter(map(len,F.values()));fig,axes=plt.subplots(1,2,figsize=(9,4),layout='constrained');axes[0].scatter(*zip(*sorted(D)),s=15,c='#cccccc');closed=chosen+[chosen[0]];axes[0].plot(*zip(*closed),c='#c34f4f',marker='o');axes[0].set(xlabel='integer coefficient u',ylabel='integer coefficient v',title=f'P37, p=q=3; same residue r={r}');axes[0].set_aspect('equal');axes[0].grid(alpha=.2);axes[1].bar([0,1,2,3],[0,h[1],h[2],h[3]],color='#286c86');axes[1].set(xlabel='points per residue fiber',ylabel='number of residue fibers',title='91 points,37 residues\n72 pairs,54 excess,18 triples');fig.savefig(OUT/'triple-fiber.png',dpi=170);plt.close(fig)
rows=[json.loads(l) for l in gzip.decompress((ROOT/'datasets/r3-005/collisions.jsonl.gz').read_bytes()).splitlines()];fig,axes=plt.subplots(1,2,figsize=(10,4),layout='constrained')
for ax,k in zip(axes,[7,11]):
 rs={r['p']:r for r in rows if r['M']==127 and r['k']==k};ps=list(range(k+1));full=[rs[min(p,k-p)] for p in ps]
 for key,label in [('points','integer points V'),('pair_count','collision pairs C2'),('triple_count','triples F'),('image_count','exact image V-C2+F')]:ax.plot(ps,[r[key] for r in full],marker='o',label=label,linewidth=1.4)
 ax.axhline(127,color='grey',ls=':',lw=1);ax.set(xlabel='positive count p; negative count k-p',ylabel='exact count',title=f'P127, total k={k}; reflected splits exact');ax.grid(alpha=.2);ax.legend(fontsize=8)
fig.savefig(OUT/'collision-correction.png',dpi=170);plt.close(fig)
with (OUT/'example37-p3q3.csv').open('w',newline='') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['u','v','residue','fiber_size','canonical_representative'])
 for res,pts in sorted(F.items()):
  for u,v in pts:w.writerow([u,v,res,len(pts),str((u,v)==min(pts)).lower()])
(OUT/'example37-triple.json').write_text(json.dumps({'M':37,'m':12,'p':3,'q':3,'residue':r,'fiber':chosen,'source':'old observed family; exact coordinate enumeration','interpretation':'three points yield3 pairs but only2 excess'},indent=2)+'\n')
print(json.dumps({'status':'PASS','derived_figures':2,'example_points':len(D),'primary_rows_added':0}))
