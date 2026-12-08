#!/usr/bin/env python3
"""Replay residual M01/N-L01 at a selected checkout; author-side evidence only."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def evaluate(root):
    sys.path.insert(0, str(root))
    from verification.dependencies import impact, validate_review
    from powersum.map_views import slice_map
    from verification.view_checker import check
    result = {'checked_sha': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip(),
              'working_tree_dirty': bool(subprocess.check_output(['git', 'status', '--porcelain'], cwd=root, text=True).strip()),
              'scope': 'author-side residual-finding replay; not independent audit'}
    selected = ['verification/dependencies.py', 'research/references/dependency-review.csv',
                'research/references/inference-rules.json', 'research/references/propositions.json',
                'datasets/phase-2/map.json', 'research/theory/phase1-propositions.md',
                'research/theory/phase2-propositions.md']
    result['selected_input_sha256'] = {p: hashlib.sha256((root/p).read_bytes()).hexdigest() for p in selected}
    requests = [('T217', 'MAP042'), ('T217', 'MAP046'), ('T112', 'MAP043'),
                ('T108', 'MAP043'), ('C007', 'MAP043'), ('T112', 'MAP044')]
    result['map_impacts'] = [{'disabled': key, 'cell': cell, 'references': impact([key])['map_cells'].get(cell, [])}
                             for key, cell in requests]
    view = slice_map('n', 'p', [6], [5], fixed={'q': 1, 'c': 0}, filters={'primitive': True})
    assert check(view)['valid']
    with tempfile.TemporaryDirectory() as temp:
        data = Path(temp); shutil.copytree(root/'datasets/phase-2', data, dirs_exist_ok=True)
        (data/'views/primitive-probe.json').write_text(json.dumps(view))
        result['view_impacts'] = impact(['T217'], data_dir=data)['view_members'].get('primitive-probe.json', [])
    outcomes = {}
    for text in ['T999を用いる。', 'T999 を用いる。']:
        with tempfile.TemporaryDirectory() as temp:
            data = Path(temp)
            for path in ['research/references/propositions.json', 'research/references/references.csv',
                         'research/references/dependency-review.csv', 'research/references/inference-rules.json',
                         'research/theory/phase1-propositions.md', 'research/theory/phase2-propositions.md',
                         'verification/inference_checker.py']:
                (data/path).parent.mkdir(parents=True, exist_ok=True);shutil.copyfile(root/path, data/path)
            path=data/'research/theory/phase1-propositions.md'
            path.write_text(path.read_text().replace('## T102', text+'\n\n## T102', 1))
            try: validate_review(data)
            except ValueError: outcomes[text] = 'rejected'
            else: outcomes[text] = 'accepted'
    result['unknown_ID_review'] = outcomes
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--expect-fixed', action='store_true')
    args=parser.parse_args();out=evaluate(args.repo.resolve())
    if args.expect_fixed:
        assert all(r['references'] and isinstance(r['references'][0], dict) for r in out['map_impacts'])
        assert out['view_impacts']
        assert set(out['unknown_ID_review'].values()) == {'rejected'}
    print(json.dumps(out, ensure_ascii=False, indent=2))
