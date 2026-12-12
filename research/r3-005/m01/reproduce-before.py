"""Reproduce both M01 bugs in an isolated, unmodified audit-HEAD checkout."""
import argparse,hashlib,json,pathlib,shutil,subprocess,sys,tempfile,zipfile

parser=argparse.ArgumentParser();parser.add_argument('--before-root',type=pathlib.Path,required=True);parser.add_argument('--output',type=pathlib.Path,required=True);args=parser.parse_args()
before=args.before_root.resolve();sha=subprocess.check_output(['git','rev-parse','HEAD'],cwd=before,text=True).strip();assert sha=='d918a07db4c0d24b21af5171935c895a95fb6c33'
sys.path.insert(0,str(before))
from verification import check_r3_005_evidence as checker

source=checker.E;results=[];payloads={};args.output.mkdir(parents=True,exist_ok=True)
try:
    for stem in ['37-3-3','127-6-6']:
        for field,value in [('input_hash','0'*64),('version','invalid-gallery')]:
            with tempfile.TemporaryDirectory() as td:
                dest=pathlib.Path(td)/'evidence';shutil.copytree(source,dest)
                archive=dest/'browser-exports.zip'
                with zipfile.ZipFile(archive) as z:entries={name:z.read(name) for name in z.namelist()}
                view=json.loads(entries[stem+'.json']);view[field]=value;payload=json.dumps(view,indent=2).encode();entries[stem+'.json']=payload
                with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as z:
                    for name,raw in entries.items():z.writestr(name,raw)
                raw=archive.read_bytes();manifest=json.loads((dest/'manifest.json').read_text());rebound={'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)};manifest['artifacts']['browser-exports.zip']=rebound;(dest/'manifest.json').write_text(json.dumps(manifest))
                checker.E=dest;result=checker.check();assert result['status']=='PASS'
                results.append({'observation':stem,'field':field,'incorrect_value':value,'before_checker':'PASS','artifact_rebound':rebound,'source_and_math_unchanged':True});payloads[stem+'/'+field+'.json']=payload
finally:checker.E=source
report={'status':'REPRODUCED','audited_head':sha,'old_evidence_source':'80d7d9ec01b8e18ae0023ccc2da2ec0f5896f137','cases':results,'scope':'Temporary copied evidence only; original saved evidence and source unchanged.'}
(args.output/'before-reproduction.json').write_text(json.dumps(report,indent=2)+'\n')
with zipfile.ZipFile(args.output/'before-fixtures.zip','w',compression=zipfile.ZIP_DEFLATED) as z:
    for name,raw in payloads.items():z.writestr(name,raw)
print(json.dumps({'status':'REPRODUCED','accepted_incorrect_views':len(results)}))
