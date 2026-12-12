"""Full evidence checks after semantic mutation and artifact digest rebinding."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import traceback
import zipfile

from verification import check_r3_005_evidence as evidence
from verification.r3_005_m01_fixtures import mutations


def check(output):
    output.mkdir(parents=True,exist_ok=True)
    original = evidence.E
    positive = evidence.check()
    with zipfile.ZipFile(original/'browser-exports.zip') as archive:
        entries = {name:archive.read(name) for name in archive.namelist()}
    subjects = [(37,3,3),(127,6,6)];records = [];fixture_payloads = {}
    try:
        for i, subject in enumerate(subjects):
            stem = '-'.join(map(str,subject));other = '-'.join(map(str,subjects[1-i]))
            view = json.loads(entries[stem+'.json']);other_view = json.loads(entries[other+'.json'])
            changes = [(kind,stem+'.json',json.dumps(bad,indent=2).encode(),ui_valid)
                       for kind,bad,ui_valid in mutations(view,other_view)]
            changes.append(('csv_from_other_observation',stem+'.csv',entries[other+'.csv'],True))
            for kind, filename, payload, ui_valid in changes:
                with tempfile.TemporaryDirectory() as td:
                    dest = Path(td)/'evidence';shutil.copytree(original,dest)
                    changed = dict(entries);changed[filename] = payload
                    with zipfile.ZipFile(dest/'browser-exports.zip','w',compression=zipfile.ZIP_DEFLATED) as archive:
                        for name, raw in changed.items():archive.writestr(name,raw)
                    raw = (dest/'browser-exports.zip').read_bytes()
                    manifest = json.loads((dest/'manifest.json').read_text())
                    rebound = {'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)}
                    manifest['artifacts']['browser-exports.zip'] = rebound
                    (dest/'manifest.json').write_text(json.dumps(manifest))
                    evidence.E = dest
                    try:evidence.check()
                    except (AssertionError,ValueError) as error:
                        frames = traceback.extract_tb(error.__traceback__)
                        semantic = any(frame.name in ('validate_pair','validate_view','validate_csv') for frame in frames)
                        if not semantic:raise AssertionError('rejected before saved-view/CSV semantics') from error
                        record = {'P':subject[0],'kind':kind,'filename':filename,'artifact_hash_rebound':rebound,'accepted':False,'semantic_rejection':True,'exception':type(error).__name__,'message':str(error),'standalone_UI_view_valid':ui_valid}
                    else:raise AssertionError('accepted rebound fixture: '+kind)
                    records.append(record);fixture_payloads[f'{subject[0]}/{kind}/'+filename] = payload
        report = {'status':'PASS','source_sha':positive['source_sha'],'positive_points':positive['semantic_export_points'],'rebound_rejections':len(records),'cases':records,'scope':'All source/data/report checks precede semantic rejection; source and mathematical data unchanged.'}
        (output/'report.json').write_text(json.dumps(report,indent=2)+'\n')
        with zipfile.ZipFile(output/'fixture-payloads.zip','w',compression=zipfile.ZIP_DEFLATED) as archive:
            for name,raw in fixture_payloads.items():archive.writestr(name,raw)
        return report
    finally:evidence.E = original


if __name__ == '__main__':
    parser = argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True)
    args = parser.parse_args();result = check(args.output)
    print(json.dumps({'status':result['status'],'rebound_rejections':result['rebound_rejections'],'positive_points':result['positive_points']}))
