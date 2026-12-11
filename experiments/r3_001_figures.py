"""Exact scoped plots from saved R3 data; no additional mathematical experiments."""
import gzip,json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
def main():
 data=ROOT/'datasets/r3-001';out=ROOT/'research/r3-001/figures';out.mkdir(exist_ok=True);m=json.loads((data/'manifest.json').read_text());tables={e['id']:[json.loads(l) for l in gzip.decompress((data/e['path']).read_bytes()).splitlines()] for e in m['datasets']}
 plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
 rows=sorted([r for r in tables['power-wide-00'] if r['modulus']==1024],key=lambda r:r['m']);fig,ax=plt.subplots(2,1,figsize=(9,6),sharex=True);ax[0].plot([r['m'] for r in rows],[int(r['residue_count']) for r in rows],'.-',color='#147768',lw=1);ax[0].set_ylabel('Image count');ax[0].axvline(10,color='#ba7347',ls='--',label='A=10');ax[0].legend();ax[0].set_title('M=1024: all 100 degrees (not a full 256-degree period)');ax[1].plot([r['m'] for r in rows],[int(r['zero_fiber']) for r in rows],label='zero fiber');ax[1].plot([r['m'] for r in rows],[int(r['fiber_max']) for r in rows],ls='--',label='largest fiber');ax[1].set_ylabel('Preimage count');ax[1].set_xlabel('Degree m');ax[1].legend();fig.tight_layout();fig.savefig(out/'period-and-fibers.png',dpi=160);plt.close(fig)
 fig,axs=plt.subplots(1,3,figsize=(12,3.6))
 for ax,(degree,M,K) in zip(axs,[(2,16,2),(2,25,3),(4,81,2)]):
  rs=sorted([r for r in tables['signed-wide'] if r['m']==degree and r['modulus']==M and r['k']==K],key=lambda r:r['p']);ax.plot([r['p'] for r in rs],[int(r['residue_count']) for r in rs],'o-',color='#147768');ax.set_title(f'm={degree}, M={M}, k={K}');ax.set_xlabel('Positive terms p (q=k-p)');ax.set_ylabel('Reachable residues');ax.set_xticks(range(K+1));ax.set_ylim(0,M+2)
 fig.suptitle('Exact fixed-total sign splits; every point shown');fig.tight_layout();fig.savefig(out/'sign-splits.png',dpi=160);plt.close(fig)
 fig,ax=plt.subplots(figsize=(9,4.5))
 for degree in [1,2,3,4,5,6,8,12,24]:
  rs=sorted([r for r in tables['saturation-wide'] if r['m']==degree],key=lambda r:r['modulus']);ax.scatter([r['modulus'] for r in rs],[r['minimum_positive_terms'] for r in rs],label=str(degree),s=22)
 ax.set_title('All 108 positive-degree local saturation families');ax.set_xlabel('Modulus M');ax.set_ylabel('Exact positive saturation threshold');ax.legend(title='Degree m',ncol=3);fig.tight_layout();fig.savefig(out/'saturation.png',dpi=160);plt.close(fig)
 print(json.dumps({'figures':3,'scope':'all declared points; no first-prefix or representative-sample claim'}))
if __name__=='__main__':main()
