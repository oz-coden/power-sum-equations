"""Replay the audit's 40 cases and additional raw-input mutations with rebound ZIPs."""
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import traceback
import warnings
import zipfile

from verification import check_r3_005_evidence as evidence
from verification.r3_005_inputs import (
    ArchiveInputError, CSVInputError, JSONInputError, STEMS, parse_json, read_exports,
)
from verification.r3_005_raw_cases import raw_json_cases


def digest(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def pack(items):
    """Preserve order and duplicate names intentionally, including invalid members."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w') as out, warnings.catch_warnings():
        warnings.filterwarnings('ignore', 'Duplicate name:', UserWarning)
        for name, raw in items:
            info = zipfile.ZipInfo(name, (2026, 12, 12, 12, 0, 0))
            out.writestr(info, raw, zipfile.ZIP_DEFLATED)
    return buf.getvalue()


def cases(exports):
    for i, stem in enumerate(STEMS):
        other = STEMS[1-i]
        j, c = stem + '.json', stem + '.csv'
        view = parse_json(exports[j])
        p, q = view['p'], view['q']

        def replace(changes):
            return list((exports | changes).items())

        def encode(**changes):
            return json.dumps(view | changes).encode()

        yield stem, 'paired_swap', 'audit40', 'slot', replace({
            j: exports[other+'.json'], c: exports[other+'.csv']})
        empty = exports[c].splitlines()[0] + b'\n0,0,0,"0;0;0","0;0;0"\n'
        yield stem, 'empty_budget_pair', 'audit40', 'slot', replace({j: encode(p=0, q=0), c: empty})
        math = parse_json((evidence.ROOT/'datasets/r3-005/manifest.json').read_bytes())
        for name, change in {
            'cross_source': dict(generation_sha=math['source_sha'], input_hash=math['input_hash']),
            'p_float': dict(p=float(p)), 'm_float': dict(m=float(view['m'])),
            'over': dict(p=2*p+1), 'under': dict(q=-1), 'both': dict(p=p+1, q=q-1),
            'origin_space': dict(origin=view['origin']+' '),
            'case_hash': dict(input_hash=view['input_hash'].upper()),
        }.items():
            layer = 'slot' if name == 'both' else 'view'
            yield stem, name, 'audit40', layer, replace({j: encode(**change)})

        for name, raw, _ in raw_json_cases(exports[j]):
            group = 'audit40' if name in ('duplicate_key', 'shadow_nan', 'shadow_infinity') else 'new'
            yield stem, name, group, 'json', replace({j: raw})
        for token in (b'[]', b'null', b'true', b'3', b'"text"'):
            yield stem, 'top_' + str(token[0]), 'new', 'view', replace({j: token})

        rows = list(csv.reader(io.StringIO(exports[c].decode())))
        old = ('residue', 'coefficient', 'duplicate', 'missing', 'overbudget', 'extra_cell')
        for name in old + ('short_row', 'empty_cell', 'duplicate_header', 'short_header',
                           'extra_header', 'repeat_header', 'blank_row', 'broken_quote', 'invalid_csv_utf8'):
            table = [row[:] for row in rows]
            if name == 'residue':
                table[1][2] = str((int(table[1][2])+1) % view['P'])
            elif name == 'coefficient':
                table[1][3] = table[1][4] = '0;0;0'
            elif name == 'duplicate':
                table[2] = table[1]
            elif name == 'missing':
                table.pop()
            elif name == 'overbudget':
                table[1][3] = '99;0;0'
            elif name == 'extra_cell':
                table[1].append('extra')
            elif name == 'short_row':
                table[1].pop()
            elif name == 'empty_cell':
                table[1][-1] = ''
            elif name == 'duplicate_header':
                table[0][1] = table[0][0]
            elif name == 'short_header':
                table[0].pop()
            elif name == 'extra_header':
                table[0].append('extra')
            elif name == 'repeat_header':
                table.append(table[0])
            elif name == 'blank_row':
                table.append([])
            buf = io.StringIO()
            csv.writer(buf).writerows(table)
            raw = buf.getvalue().encode()
            if name == 'broken_quote':
                raw += b'"unfinished'
            if name == 'invalid_csv_utf8':
                raw += b'\xff'
            layer = 'csv_math' if name in old[:-1] else 'csv'
            yield stem, name, 'audit40' if name in old else 'new', layer, replace({c: raw})

        original = list(exports.items())
        for key, invalid in ((j, encode(input_hash='0'*64)), (c, b'bad,csv\n')):
            suffix = key.split('.')[-1]
            label = 'duplicate_member' if key == j else 'bad_csv_first'
            group = 'audit40' if key == j else 'new'
            yield stem, label, group, 'zip', [(key, invalid)] + original
            yield stem, 'bad_last_' + suffix, 'new', 'zip', original + [(key, invalid)]
            yield stem, 'same_member_' + suffix, 'new', 'zip', original + [(key, exports[key])]
            yield stem, 'absent_' + suffix, 'new', 'zip', [x for x in original if x[0] != key]
            yield stem, 'path_' + suffix, 'new', 'zip', [
                ('./'+n if n == key else n, raw) for n, raw in original]
        yield stem, 'unknown_member', 'new', 'zip', original + [(stem+'.txt', b'extra')]


def layer_of(error):
    for cls, name in [(ArchiveInputError, 'zip'), (JSONInputError, 'json'), (CSVInputError, 'csv')]:
        if isinstance(error, cls):
            return name
    for frame in reversed(traceback.extract_tb(error.__traceback__)):
        if frame.name in ('validate_csv', 'validate_view', 'validate_pair'):
            return {'validate_csv':'csv_math', 'validate_view':'view', 'validate_pair':'slot'}[frame.name]
    raise AssertionError('failure outside input validation') from error


def run(output):
    positive = evidence.check()
    output.mkdir(parents=True, exist_ok=True)
    exports = read_exports((evidence.E/'browser-exports.zip').read_bytes())
    records, payloads = [], []
    with tempfile.TemporaryDirectory() as tmp:
        dest = Path(tmp)/'copy'
        shutil.copytree(evidence.E, dest)
        manifest = parse_json((dest/'manifest.json').read_bytes())
        for stem, name, group, expected, items in cases(exports):
            raw = pack(items)
            bound = digest(raw)
            (dest/'browser-exports.zip').write_bytes(raw)
            manifest['artifacts']['browser-exports.zip'] = bound
            (dest/'manifest.json').write_text(json.dumps(manifest))
            key = stem+'_'+name
            try:
                evidence.check(dest)
            except (ValueError, AssertionError) as error:
                layer = layer_of(error)
                if layer != expected:
                    raise AssertionError((key, expected, layer)) from error
                detail = str(error) or traceback.extract_tb(error.__traceback__)[-1].line
                records.append(dict(case=key, group=group, expected=expected, rejected_at=layer,
                                    reason=detail, artifact=bound))
                payloads.append((key+'.zip', raw))
            else:
                raise AssertionError('accepted rebound case: '+key)
    counts = Counter(r['group'] for r in records)
    assert len(set(k for k, _ in payloads)) == len(records)
    assert counts == {'audit40': 40, 'new': 92}, counts
    report = dict(status='PASS', head_sha=subprocess.check_output(
        ['git','rev-parse','HEAD'], cwd=evidence.ROOT, text=True).strip(),
        source_sha=positive['source_sha'], counts=counts, positive_points=positive['semantic_export_points'],
        layers=Counter(r['rejected_at'] for r in records), cases=records)
    (output/'report.json').write_text(json.dumps(report, indent=2)+'\n')
    (output/'rebound.zip').write_bytes(pack(payloads))
    return {k:v for k,v in report.items() if k != 'cases'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True, type=Path)
    print(json.dumps(run(parser.parse_args().output)))
