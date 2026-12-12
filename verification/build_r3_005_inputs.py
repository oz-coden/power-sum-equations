"""Build immutable R3-005 input evidence, then check the supplemental receipts."""
import argparse
from collections import Counter
import gzip
import io
import json
from pathlib import Path
import shutil
import zipfile

from verification import check_r3_005_evidence as ev
from verification import r3_005_input_regression as regression
from verification import r3_005_m01_rebinding as m01
from verification.r3_005_inputs import parse_json, read_exports, STEMS

ROOT, E = ev.ROOT, ev.E
CHANGED = sorted(['verification/check_r3_005_evidence.py', 'verification/browser_r3_005.py',
                  'verification/r3_005_view.py', '.github/workflows/r3-005.yml'])
EXTRA = ('manifest.json', 'before.json', 'preservation.json.gz', 'unittest.log',
         'm01/report.json', 'm01/fixture-payloads.zip', 'inputs/report.json', 'inputs/rebound.zip')


def write(file, value):
    raw = (json.dumps(value, ensure_ascii=False, indent=2)+'\n').encode()
    file.write_bytes(gzip.compress(raw, mtime=0) if file.suffix == '.gz' else raw)


def tree(commit):
    result = {}
    for row in ev.git('ls-tree', '-rz', commit).split(b'\0')[:-1]:
        header, name = row.split(b'\t', 1)
        mode, kind, blob = header.decode().split()
        assert kind == 'blob'
        result[name.decode()] = (mode, blob)
    return result


def preservation(head):
    base = tree('083e50b9e0e658050adb135a097ec929fa3cdcbd')
    old, now = tree(ev.BASE), tree(head)
    assert len(base) == 822 and len(old) == 901 and base.items() <= now.items()
    assert old.keys() <= now.keys()
    assert sorted(p for p in old if old[p] != now[p]) == CHANGED
    added = sorted(now.keys() - old.keys())
    assert set(added) == set(ev.SOURCES) - old.keys()
    records = []
    for path in sorted(old):
        mode, blob = old[path]
        if path in CHANGED:
            continue
        raw = (ROOT/path).read_bytes()
        assert raw == ev.git('cat-file', 'blob', blob)
        records.append(dict(path=path, mode=mode, blob=blob, **ev.binding(raw)))
    return dict(baseline=ev.BASE, source=head, old822=len(base), changed=CHANGED,
                added_at_source=added, removed=[], unchanged=records)


def build(work):
    head = ev.git('rev-parse','HEAD').decode().strip()
    sha_tree = ev.git('rev-parse','HEAD^{tree}').decode().strip()
    assert not ev.git('status','--porcelain','--untracked-files=no')
    preserved = preservation(head)
    source = ev.source_files(head, sha_tree)
    assert source == {p:ev.binding((ROOT/p).read_bytes()) for p in ev.SOURCES}
    E.mkdir()
    for name, path in [('self-verification.json.gz', work/'self.json'),
                       ('browser.json.gz', work/'browser/report.json')]:
        raw = path.read_bytes()
        assert parse_json(raw)['head_sha'] == head
        (E/name).write_bytes(gzip.compress(raw,mtime=0))
    for name in ('P37.png','P127.png'):
        shutil.copyfile(work/'browser'/name, E/name)
    with zipfile.ZipFile(E/'browser-exports.zip','w',zipfile.ZIP_DEFLATED) as z:
        for stem in STEMS:
            for suffix in ('.csv','.json'):
                name = stem+suffix
                z.writestr(name, (work/'browser'/name).read_bytes())
    write(E/'manifest.json', dict(
        schema_version='r3-005-inputs-1', source_sha=head, source_tree=sha_tree, sources=source,
        prior_audited_head=ev.BASE, prior_evidence_source=ev.PRIOR, numeric_source=ev.GENERATION,
        data={str(p.relative_to(ROOT)):ev.binding(p.read_bytes())
              for p in sorted((ROOT/'datasets/r3-005').iterdir()) if p.is_file()},
        artifacts={p:ev.binding((E/p).read_bytes()) for p in ev.ARTIFACTS},
        assessment='owner verification, independent differential review pending'))
    ev.check()
    write(E/'preservation.json.gz', preserved)
    shutil.copyfile(work/'before.json', E/'before.json')
    shutil.copyfile(work/'unittest.log', E/'unittest.log')
    m01.check(E/'m01')
    regression.run(E/'inputs')
    write(E/'repair-manifest.json', dict(source_sha=head, source_tree=sha_tree,
          files={p:ev.binding((E/p).read_bytes()) for p in EXTRA}))


def payloads(raw, expected):
    """Check multiplicities even for the outer fixture transport archives."""
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        infos = z.infolist()
        assert Counter(i.orig_filename for i in infos) == Counter(expected.keys())
        for item in infos:
            assert item.filename == item.orig_filename
            assert ev.binding(z.read(item)) == expected[item.filename]


def verify():
    result = ev.check()
    head = result['source_sha']
    m = parse_json((E/'repair-manifest.json').read_bytes())
    assert (m['source_sha'], m['source_tree']) == (head, result['source_tree'])
    assert m['files'] == {p:ev.binding((E/p).read_bytes()) for p in EXTRA}
    saved = parse_json(gzip.decompress((E/'preservation.json.gz').read_bytes()))
    assert saved == preservation(head) and len(saved['unchanged']) == 897
    assert 'Ran 7 tests' in (E/'unittest.log').read_text() and (E/'unittest.log').read_text().strip().endswith('OK')
    old = parse_json((E/'m01/report.json').read_bytes())
    historical = E.parent/'r3-005-m01'
    reference = parse_json((historical/'rebinding-report.json').read_bytes())
    assert old['status'] == 'PASS' and old['source_sha'] == head
    assert old['rebound_rejections'] == len(old['cases']) == 58 and old['positive_points'] == 434
    for actual, prior in zip(old['cases'], reference['cases'], strict=True):
        assert actual['semantic_rejection'] is True and actual['accepted'] is False
        assert all(actual[k] == prior[k] for k in ('kind','P','filename','standalone_UI_view_valid'))
    with zipfile.ZipFile(historical/'fixture-payloads.zip') as z:
        infos = z.infolist()
        assert len(infos) == len(set(i.orig_filename for i in infos)) == 58
        originals = {i.orig_filename: ev.binding(z.read(i)) for i in infos}
    payloads((E/'m01/fixture-payloads.zip').read_bytes(), originals)
    report = parse_json((E/'inputs/report.json').read_bytes())
    assert report['status']=='PASS' and report['head_sha']==report['source_sha']==head
    assert report['counts']=={'audit40':40,'new':92} and report['positive_points']==434
    inputs = report['cases']
    assert len(inputs)==132 and Counter(r['group'] for r in inputs)==report['counts']
    assert Counter(r['rejected_at'] for r in inputs)==report['layers']
    expected = {}
    exports = read_exports((E/'browser-exports.zip').read_bytes())
    for rec, (stem,kind,group,layer,_) in zip(inputs,regression.cases(exports),strict=True):
        assert rec['case']==stem+'_'+kind and rec['group']==group
        assert rec['expected']==rec['rejected_at']==layer and rec['reason']
        expected[rec['case']+'.zip'] = rec['artifact']
    assert len(expected)==132
    payloads((E/'inputs/rebound.zip').read_bytes(), expected)
    before = parse_json((E/'before.json').read_bytes())
    assert before['head']==ev.BASE and len(before['cases'])==6
    for case in before['cases']:
        assert case['exit']==0 and case['checker']=='PASS'
        assert case['artifact']==expected[case['case']+'.zip']
    return dict(**result, m01=58, audit40=40, additional=92, unchanged=897)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--build', type=Path, help='assemble once from a clean source checkout')
    args = parser.parse_args()
    if args.build:
        build(args.build)
    print(json.dumps(verify()))
