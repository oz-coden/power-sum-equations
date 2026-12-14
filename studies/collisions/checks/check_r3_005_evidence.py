"""Source-bound evidence plus semantic export verification; not a new general proof."""
import gzip,hashlib,json,pathlib,subprocess
from functools import lru_cache
from verification.r3_005_inputs import parse_json, read_exports, SUBJECTS, STEMS
from verification.r3_005_raw_cases import raw_json_cases
from verification.r3_005_view import validate_pair
from verification.r3_005_m01_fixtures import mutations
ROOT=pathlib.Path(__file__).resolve().parents[1];E=ROOT/'verification/evidence/r3-005-inputs'
SOURCES=['experiments/r3_005.py','experiments/analyze_r3_005.py','verification/r3_005_checker.py','verification/r3_005_exports.py','verification/r3_005_preservation.py','verification/r3_005_research.py','verification/test_r3_005.py','verification/run_r3_005.py','verification/browser_r3_005.py','verification/check_r3_005_evidence.py','research/r3-005/plan.json','research/r3-005/mathematics.md','research/r3-005/result-registry.json','research/r3-005/hypotheses.json','research/r3-005/prime-power-frontiers.json','research/r3-005/scope-counterexample.json','research/r3-005/symbolic-study.json','research/r3-005/monotonic.smt2','research/r3-005/concave.smt2','research/r3-005/discovery-freeze.md','research/r3-005/discovery-observations.json','research/r3-005/confirmation-observations.json','research/r3-005/comparison-observations.json','research/r3-005/gallery-observations.json','research/r3-005/reproduce.py','research/r3-005/evaluation-overlay.json','research/r3-005/correction-L01.md','analysis/r3-004.html','analysis/r3-004-math.js','analysis/r3-004-app.js']
SOURCES += ['verification/r3_005_view.py','verification/r3_005_m01_fixtures.py','verification/test_r3_005_m01.py','verification/r3_005_m01_preservation.py','verification/r3_005_m01_rebinding.py','verification/build_r3_005_m01_evidence.py','.github/workflows/r3-005.yml']
SOURCES += [
    'verification/r3_005_inputs.py', 'verification/r3_005_raw_cases.py',
    'verification/r3_005_input_regression.py', 'verification/test_r3_005_inputs.py',
    'verification/build_r3_005_inputs.py', 'research/r3-005/inputs/README.md',
]
ARTIFACTS = ('self-verification.json.gz', 'browser.json.gz', 'browser-exports.zip', 'P37.png', 'P127.png')
BASE = '3253118641bc80baf3dad53bad45c0844a640299'
PRIOR = '339012e43babd9bd44dae908103b48c10d318212'
GENERATION = '01f2fd0499f8019965b5ae1948378abe61e5d1eb'


def binding(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


@lru_cache(maxsize=1)
def source_files(head, tree):
    # Cache only committed blobs. Working files are checked again on every call.
    assert git('rev-parse', head+'^{tree}').decode().strip() == tree
    assert git('rev-parse', head+'^').decode().strip() == BASE
    return {p:binding(git('show', head+':'+p)) for p in SOURCES}


@lru_cache(maxsize=1)
def observation_rows(compressed):
    # The cache key is the actual input bytes, never a mutable path.
    wanted = {f'R35S-{P}-{(P-1)//3}-{p}-{q}' for P,p,q in SUBJECTS}
    seen, rows = set(), {}
    for line in gzip.decompress(compressed).splitlines():
        row = parse_json(line)
        key = row['record_id']
        if key in seen:
            raise ValueError('duplicate collision record id')
        seen.add(key)
        if key in wanted:
            rows[key] = row
    assert set(rows) == wanted
    return rows


def check_browser(report, exports):
    assert report['real_http'] is True and report['browser'] == '136.0.7103.25'
    assert report['playwright'] == '1.62.0' and report['all_views'] == 218
    assert not report['page_errors'] and len(report['views']) == 2
    gallery = parse_json((ROOT/'research/r3-005/gallery-observations.json').read_bytes())
    assert [(v['P'],v['p'],v['q']) for v in gallery] == list(SUBJECTS)
    expected = [(v['P'], kind, valid) for i,v in enumerate(gallery)
                for kind, _, valid in mutations(v, gallery[1-i])]
    actual = report['m01_contract']
    assert len(actual) == len(expected) == 56
    for case, (P, kind, valid) in zip(actual, expected, strict=True):
        assert (case['P'],case['kind']) == (P,kind)
        assert case['UI_accepts'] is case['Python_view_accepts'] is valid
        assert case['recovered'] is True and case['saved_slot_accepts'] is False

    rows = observation_rows((ROOT/'datasets/r3-005/collisions.jsonl.gz').read_bytes())
    total = 0
    for v, subject, stem in zip(report['views'], SUBJECTS, STEMS, strict=True):
        P,p,q = subject
        view = parse_json(exports[stem+'.json'])
        n = validate_pair(exports[stem+'.csv'], view, subject)
        row = rows[f'R35S-{P}-{(P-1)//3}-{p}-{q}']
        assert (v['P'],v['p'],v['q']) == subject
        assert all(v[k] == row[k] for k in ('record_id','family_id','histogram','points'))
        assert v['points'] == n and v['CSV_semantic'] is True and v['restore'] is True
        assert v['new_data_source'] == GENERATION
        total += n
    assert total == 434
    # Validate raw test receipts only after the saved pair itself passed.
    expected_raw = [(stem, label, binding(raw), valid) for stem, view in zip(STEMS, gallery, strict=True)
                    for label, raw, valid in raw_json_cases(json.dumps(view, indent=2).encode()) if valid is not None]
    for case, (stem, label, digest, valid) in zip(report['raw_cases'], expected_raw, strict=True):
        assert (case['stem'],case['kind'],case['payload']) == (stem,label,digest)
        assert case['UI_accepts'] is valid and case['recovered'] is True
    return total


def check(directory=None):
    if not __debug__:
        raise RuntimeError('evidence verification requires Python assertions')
    directory = E if directory is None else directory
    m = parse_json((directory/'manifest.json').read_bytes())
    head, tree = m['source_sha'], m['source_tree']
    assert m['schema_version'] == 'r3-005-inputs-1'
    assert m['prior_audited_head'] == BASE and m['prior_evidence_source'] == PRIOR
    assert m['numeric_source'] == GENERATION
    assert m['sources'] == source_files(head, tree)
    # Code bindings identify the archived source. The scientific inputs must still agree.
    for p in SOURCES:
        if p.endswith(('/plan.json','-observations.json','/prime-power-frontiers.json')):
            assert m['sources'][p] == binding((ROOT/p).read_bytes())
    assert m['data'] == {str(p.relative_to(ROOT)):binding(p.read_bytes())
                         for p in (ROOT/'datasets/r3-005').iterdir() if p.is_file()}
    files = {name:(directory/name).read_bytes() for name in ARTIFACTS}
    assert m['artifacts'] == {name:binding(raw) for name,raw in files.items()}
    exports = read_exports(files['browser-exports.zip'])
    r = parse_json(gzip.decompress(files['self-verification.json.gz']))
    b = parse_json(gzip.decompress(files['browser.json.gz']))
    assert r['status'] == b['status'] == 'PASS' and r['head_sha'] == b['head_sha'] == head
    assert r['tree'] == tree and r['legacy_stages'] == 68 and r['added_stages'] == len(r['checks']) == 6
    results = [c['result'] for c in r['checks']]
    assert all(c.get('status','PASS') == 'PASS' for c in results)
    assert results[0]['primary_rows'] == 9846 and results[0]['failures'] == []
    assert results[1]['ordinary_proofs'] == 6 and results[1]['SMT_proofs'] == 0
    assert 'Ran 17 tests' in results[2]['unittest_output']
    assert results[3]['unchanged_files'] == 822 and results[4]['exact_export_points'] == 1534
    total = check_browser(b, exports)
    return dict(status='PASS', source_sha=head, source_tree=tree, source_bindings=len(SOURCES),
                semantic_export_points=total, assessment='owner verification, independent review pending')


if __name__ == '__main__':
    print(json.dumps(check()))
