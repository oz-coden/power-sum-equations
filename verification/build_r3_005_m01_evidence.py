"""Package validations run at a committed source, preserving historical evidence."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import zipfile

from verification.check_r3_005_evidence import SOURCES

ROOT = Path(__file__).resolve().parents[1]


def build(validation_report, browser_output, output):
    if output.exists():raise ValueError('refuse to overwrite saved evidence')
    head = subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    tree = subprocess.check_output(['git','rev-parse','HEAD^{tree}'],cwd=ROOT,text=True).strip()
    validation = json.loads(validation_report.read_text())
    browser = json.loads((browser_output/'report.json').read_text())
    assert validation['head_sha']==browser['head_sha']==head and validation['tree']==tree
    assert validation['status']==browser['status']=='PASS' and len(browser['m01_contract'])==56
    digest = lambda raw:hashlib.sha256(raw).hexdigest()
    source_hashes = {}
    for path in SOURCES:
        raw = (ROOT/path).read_bytes()
        assert raw==subprocess.check_output(['git','show',head+':'+path],cwd=ROOT)
        source_hashes[path]=digest(raw)
    output.mkdir(parents=True)
    (output/'self-verification.json.gz').write_bytes(gzip.compress(validation_report.read_bytes(),mtime=0))
    (output/'browser.json.gz').write_bytes(gzip.compress((browser_output/'report.json').read_bytes(),mtime=0))
    with zipfile.ZipFile(output/'browser-exports.zip','w',compression=zipfile.ZIP_DEFLATED) as archive:
        for stem in ['37-3-3','127-6-6']:
            for extension in ['csv','json']:
                name=stem+'.'+extension;archive.writestr(name,(browser_output/name).read_bytes())
    for name in ['P37.png','P127.png']:shutil.copyfile(browser_output/name,output/name)
    names=['self-verification.json.gz','browser.json.gz','browser-exports.zip','P37.png','P127.png']
    manifest={'schema_version':'r3-005-evidence-1','source_sha':head,'source_tree':tree,'source_hashes':source_hashes,
              'data_hashes':{str(path.relative_to(ROOT)):digest(path.read_bytes()) for path in sorted((ROOT/'datasets/r3-005').iterdir()) if path.is_file()},
              'artifacts':{name:{'sha256':digest((output/name).read_bytes()),'bytes':(output/name).stat().st_size} for name in names},
              'assessment':'owner self-verification of M01 repair, not independent differential audit',
              'numeric_source':'01f2fd0499f8019965b5ae1948378abe61e5d1eb',
              'prior_evidence_source':'80d7d9ec01b8e18ae0023ccc2da2ec0f5896f137',
              'prior_audited_head':'d918a07db4c0d24b21af5171935c895a95fb6c33',
              'browser_contract':'strict complete live view plus expected observation slot and exact CSV; R3-004 live provenance differs from R3-005 data provenance'}
    (output/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    return {'source_sha':head,'source_tree':tree,'source_bindings':len(source_hashes),'artifacts':len(names),'output':str(output)}


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--validation-report',type=Path,required=True);parser.add_argument('--browser-output',type=Path,required=True);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();print(json.dumps(build(args.validation_report,args.browser_output,args.output)))
