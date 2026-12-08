"""Declared proof dependencies and reverse indexes into generated artifacts.

This is structural checking and a manually reviewed dependency ledger. It does
not prove that arbitrary mathematical prose has no hidden logical dependencies.
"""
import ast
import csv
import json
import re
from pathlib import Path
from .subject_contract import require

ROOT = Path(__file__).resolve().parents[1]


def proof_sections(text):
    text = re.sub(r'^<a id=.*\n', '', text, flags=re.M)
    return {m[1]: m[0].strip() for m in re.finditer(
        r'^## (T\d{3})[^\n]*\n.*?(?=^## T\d{3}|\Z)', text, re.M | re.S)}


def closure(nodes, disabled):
    by = {n['id']: n for n in nodes}
    require(len(by) == len(nodes), 'Duplicate dependency node')
    require(all(d in by for n in nodes for d in n['dependencies']), 'Missing dependency')
    active, done = set(), set()

    def visit(key):
        require(key not in active, 'Cyclic proof dependency')
        if key in done:
            return
        active.add(key)
        for parent in by[key]['dependencies']:
            visit(parent)
        active.remove(key)
        done.add(key)

    for key in by:
        visit(key)
    affected = set(disabled)
    require(affected <= by.keys(), 'Unknown disabled proposition')
    while True:
        added = {key for key, node in by.items()
                 if affected.intersection(node['dependencies'])} - affected
        if not added:
            return affected
        affected.update(added)


def validate_review(root=ROOT):
    graph = json.loads((root / 'research/references/propositions.json').read_text())
    by = {n['id']: n for n in graph['nodes']}
    closure(graph['nodes'], [])
    sections = {}
    for name in ['phase1-propositions.md', 'phase2-propositions.md']:
        sections.update(proof_sections((root / 'research/theory' / name).read_text()))
    with (root / 'research/references/dependency-review.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    require(len(rows) == len(sections) == 37 and {r['proposition_id'] for r in rows} == sections.keys(), 'Proof review coverage')
    for row in rows:
        key = row['proposition_id']
        parents = list(filter(None, row['proof_dependencies'].split(';')))
        require(parents == by[key]['dependencies'], 'Review and DAG disagree: ' + key)
        mentions = set(re.findall(r'\bT\d{3}\b', sections[key])) - {key}
        recorded = set(filter(None, row['textual_references'].split(';')))
        require(recorded == mentions, 'Stale proof-text reference review: ' + key)
        require(all(k in by for k in recorded), 'Unknown textual proposition')
        if key.startswith('T2'):
            require(by[key]['statement'] == sections[key].removeprefix('## '), 'Proposition text differs from proof: ' + key)
    rules = json.loads((root / 'research/references/inference-rules.json').read_text())['rules']
    require(len(rules) == len({r['id'] for r in rules}) == 16, 'Inference rule coverage')
    require(all(dep in by for r in rules for dep in r['dependencies']), 'Rule theorem dependency')
    syntax=ast.parse((root/'verification/inference_checker.py').read_text())
    declared=next(ast.literal_eval(n.value) for n in ast.walk(syntax)
                  if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='rules' for t in n.targets))
    require({r['id'] for r in rules}==declared,'Rule ledger differs from implemented checker')
    return {'proposition_reviews': len(rows), 'inference_rule_reviews': len(rules)}


def impact(disabled, root=ROOT, data_dir=None):
    graph = json.loads((root / 'research/references/propositions.json').read_text())
    affected = closure(graph['nodes'], disabled)
    rules = json.loads((root / 'research/references/inference-rules.json').read_text())['rules']
    invalid_rules = {r['id'] for r in rules if affected.intersection(r['dependencies'])}
    data = root / 'datasets/phase-2' if data_dir is None else Path(data_dir)
    cells = {}
    for cell in json.loads((data / 'map.json').read_text())['cells']:
        used = {c['proof_id'] for c in cell['record']['claims']}
        if used & affected:
            cells[cell['cell_id']] = sorted(used & affected)
    views = {}
    for path in sorted((data / 'views').glob('*.json')):
        entries = []
        view = json.loads(path.read_text())
        for y, row in enumerate(view['cells']):
            for x, cell in enumerate(row):
                for index, member in enumerate(cell['members']):
                    used = {c['proof_id'] for c in member['claims']} & affected
                    if used:
                        entries.append({'row': y, 'column': x, 'member': index, 'proofs': sorted(used)})
        if entries:
            views[path.name] = entries
    certificates = {}
    for path in sorted((data / 'certificates').glob('*.json')):
        cert = json.loads(path.read_text())['certificate']
        used = {n['rule'] for n in cert['nodes']} & invalid_rules
        if used:
            certificates[path.name] = sorted(used)
    local = []
    if 'T217' in affected:
        local = sorted(p.name for p in (data / 'local').glob('*.json'))
    return {'disabled': sorted(disabled), 'affected_nodes': sorted(affected),
            'affected_inference_rules': sorted(invalid_rules), 'map_cells': cells,
            'view_members': views, 'inference_certificates': certificates,
            'local_certificates': local,
            'scope': 'declared mathematical dependencies; provenance citations are not proof premises',
            'automatic_disabling_performed': False}


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('disabled', nargs='+')
    args = parser.parse_args()
    validate_review()
    print(json.dumps(impact(args.disabled), ensure_ascii=False, indent=2))
