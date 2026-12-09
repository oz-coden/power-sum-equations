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
# Repository IDs use ASCII digits. Japanese text may directly precede/follow an
# ID; ASCII identifier characters and Unicode numeric characters cannot border
# an ID. Japanese letters remain valid prose boundaries.
ID_PATTERN = re.compile(r'(?<![A-Za-z0-9_])(?:[CTKR][0-9]{3}|P[0-9]{2})(?![A-Za-z0-9_])')
REFERENCE_ROLES = ('premise', 'related_method', 'comparison', 'counterexample',
                   'explanation', 'declaration', 'source')
IMPACT_ROOTS = ('T201', 'T206', 'T217', 'T112', 'T108', 'C007', 'R006')


def extract_ids(text):
    """Extract explicit repository IDs, including Markdown and Japanese prose."""
    return {match.group() for match in ID_PATTERN.finditer(text)
            if (match.start() == 0 or not text[match.start()-1].isnumeric())
            and (match.end() == len(text) or not text[match.end()].isnumeric())}


def proof_sections(text):
    text = re.sub(r'^<a id=.*\n', '', text, flags=re.M)
    return {m[1]: m[0].strip() for m in re.finditer(
        r'^## (T[0-9]{3})(?![A-Za-z0-9_])[^\n]*\n.*?(?=^## T[0-9]{3}(?![A-Za-z0-9_])|\Z)', text, re.M | re.S)}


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
    with (root / 'research/references/references.csv').open() as stream:
        sources = {r['reference_id'] for r in csv.DictReader(stream)}
    require(len(rows) == len(sections) == 37 and {r['proposition_id'] for r in rows} == sections.keys(), 'Proof review coverage')
    for row in rows:
        key = row['proposition_id']
        parents = list(filter(None, row['proof_dependencies'].split(';')))
        require(parents == by[key]['dependencies'], 'Review and DAG disagree: ' + key)
        def ids(field):
            values = list(filter(None, row[field].split(';')))
            require(len(values) == len(set(values)), 'Duplicate review reference: ' + key)
            return set(values)
        mentions = extract_ids(sections[key]) - {key}
        recorded = ids('textual_references')
        require(recorded == mentions, 'Stale proof-text reference review: ' + key)
        require(recorded <= by.keys() | sources, 'Unknown textual reference: ' + key)
        roles = {role: ids(role + '_references') for role in REFERENCE_ROLES}
        classified = set()
        for role, values in roles.items():
            require(not classified.intersection(values), 'Conflicting reference classification: ' + key)
            classified.update(values)
        require(classified == mentions, 'Missing/extra reference classification: ' + key)
        require(roles['premise'] == mentions.intersection(parents), 'Proof-premise classification differs from DAG: ' + key)
        require(roles['source'] == mentions.intersection(sources), 'Source classification: ' + key)
        related = ids('related_legacy_proofs')
        require(related == set(by[key].get('related_legacy_proofs', [])) and related <= by.keys(), 'Related proof review: ' + key)
        require(roles['related_method'] <= related, 'Undeclared related method: ' + key)
        require(ids('nonpremise_textual_references') == mentions - roles['premise'], 'Nonpremise review: ' + key)
        # A heading may declare several claim IDs, such as [C062,C063].
        own_claims = extract_ids(sections[key].splitlines()[0]) - {key}
        require(roles['declaration'] == own_claims.intersection(by), 'Claim declaration classification: ' + key)
        require(bool(row['review_rationale'].strip()), 'Missing manual review rationale: ' + key)
        if key.startswith('T2'):
            require(by[key]['statement'] == sections[key].removeprefix('## '), 'Proposition text differs from proof: ' + key)
    rules = json.loads((root / 'research/references/inference-rules.json').read_text())['rules']
    require(len(rules) == len({r['id'] for r in rules}) == 16, 'Inference rule coverage')
    require(all(dep in by for r in rules for dep in r['dependencies']), 'Rule theorem dependency')
    require(all(r.get('review_rationale', '').strip() for r in rules), 'Missing rule dependency rationale')
    syntax=ast.parse((root/'verification/inference_checker.py').read_text())
    declared=next(ast.literal_eval(n.value) for n in ast.walk(syntax)
                  if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='rules' for t in n.targets))
    require({r['id'] for r in rules}==declared,'Rule ledger differs from implemented checker')
    return {'proposition_reviews': len(rows), 'inference_rule_reviews': len(rules)}


def record_references(record):
    """Typed explicit references; JSON pointers address the original record.

    Source citations concern provenance, not truth of a mathematical guarantee.
    Record validation remains the responsibility of the public map checker.
    """
    refs = []
    for index, claim in enumerate(record['claims']):
        refs.append({'kind': 'guarantee', 'reference_id': claim['proof_id'],
                     'path': f'/claims/{index}/proof_id'})
        for j, source in enumerate(claim['reference_ids']):
            refs.append({'kind': 'source_citation', 'owner_kind': 'guarantee',
                         'reference_id': source, 'path': f'/claims/{index}/reference_ids/{j}'})
    for index, condition in enumerate(record['necessary_conditions']):
        refs.append({'kind': 'necessary_condition', 'reference_id': condition['proof_id'],
                     'path': f'/necessary_conditions/{index}/proof_id'})
    if record['open_problem'] is not None:
        refs.append({'kind': 'open_problem', 'reference_id': record['open_problem']['claim_id'],
                     'path': '/open_problem/claim_id'})
        for index, source in enumerate(record['open_problem']['reference_ids']):
            refs.append({'kind': 'source_citation', 'owner_kind': 'open_problem',
                         'reference_id': source, 'path': f'/open_problem/reference_ids/{index}'})
    return refs


def impact(disabled, root=ROOT, data_dir=None):
    graph = json.loads((root / 'research/references/propositions.json').read_text())
    node_ids = {n['id'] for n in graph['nodes']}
    with (root / 'research/references/references.csv').open() as stream:
        source_ids = {r['reference_id'] for r in csv.DictReader(stream)}
    disabled = set(disabled)
    require(disabled <= node_ids | source_ids, 'Unknown disabled ID')
    affected = closure(graph['nodes'], disabled & node_ids)
    changed_sources = disabled & source_ids
    def uses(record):
        refs = record_references(record)
        require(all(r['reference_id'] in (source_ids if r['kind'] == 'source_citation' else node_ids)
                    for r in refs), 'Unknown artifact reference')
        return [r for r in refs if r['reference_id'] in affected | changed_sources]
    rules = json.loads((root / 'research/references/inference-rules.json').read_text())['rules']
    invalid_rules = {r['id'] for r in rules if affected.intersection(r['dependencies'])}
    data = root / 'datasets/phase-2' if data_dir is None else Path(data_dir)
    cells = {}
    for cell in json.loads((data / 'map.json').read_text())['cells']:
        used = uses(cell['record'])
        if used:
            cells[cell['cell_id']] = used
    views = {}
    for path in sorted((data / 'views').glob('*.json')):
        entries = []
        view = json.loads(path.read_text())
        for y, row in enumerate(view['cells']):
            for x, cell in enumerate(row):
                for index, member in enumerate(cell['members']):
                    used = uses(member)
                    if used:
                        entries.append({'row': y, 'column': x, 'member': index, 'references': used})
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
    node_citations = [{'node_id': n['id'], 'reference_id': source, 'path': f'/source/{i}'}
                      for n in graph['nodes'] for i, source in enumerate(n['source']) if source in changed_sources]
    return {'index_version': '2', 'disabled': sorted(disabled), 'affected_nodes': sorted(affected),
            'changed_source_ids': sorted(changed_sources), 'node_source_citations': node_citations,
            'affected_inference_rules': sorted(invalid_rules), 'map_cells': cells,
            'view_members': views, 'inference_certificates': certificates,
            'local_certificates': local,
            'scope': 'typed guarantee/necessary-condition/open-problem/source references; source changes do not invalidate mathematical nodes',
            'automatic_disabling_performed': False}


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('disabled', nargs='+')
    args = parser.parse_args()
    validate_review()
    print(json.dumps(impact(args.disabled), ensure_ascii=False, indent=2))
