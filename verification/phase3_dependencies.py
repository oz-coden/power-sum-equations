"""Union proof DAG impact query; logical equivalences are not proof edges."""
import argparse,json
from pathlib import Path
from .dependencies import closure,impact
ROOT=Path(__file__).resolve().parents[1]


def query(changed):
    old=json.loads((ROOT/'research/references/propositions.json').read_text())['nodes']
    extension=json.loads((ROOT/'research/references/phase3-propositions.json').read_text())['nodes']
    affected=closure(old+extension,changed)
    legacy={n['id'] for n in old}
    return {'changed':sorted(set(changed)),'affected_nodes_union':sorted(affected),
            'historical_artifact_impact':impact(sorted(set(changed)&legacy)) if set(changed)&legacy else None,
            'new_components':{'search correctness':sorted(affected&{'T301','T302','T303','T305'}),
                              'checkpoint correctness':sorted(affected&{'T304'}),
                              'minimum-height data':sorted(affected&{'T306'}),
                              'easy inverse control':sorted(affected&{'T307'})},
            'automatic_disabling_performed':False}

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('changed',nargs='+');a=ap.parse_args();print(json.dumps(query(a.changed),ensure_ascii=False,indent=2))
