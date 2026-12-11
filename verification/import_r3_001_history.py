"""Restore exact archived source objects into a checkout; never update Git refs."""
import base64,gzip,hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ARCHIVE_SHA256='c197f85470b5367892aa959d92ec9f9376f02b40c1723ac98b2082486836b144'
def restore_history(root=ROOT,always_validate=True):
 if not always_validate and subprocess.run(['git','cat-file','-e','307f27afacdfb5000366be57564e8b0e3bb688f5^{commit}'],cwd=root,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0:return
 packed=(root/'verification/evidence/r3-001/source-objects.json.gz').read_bytes()
 if hashlib.sha256(packed).hexdigest()!=ARCHIVE_SHA256:raise ValueError('historical source archive hash')
 archive=json.loads(gzip.decompress(packed));assert archive['schema_version']=='r3-001-source-objects-1'
 for item in archive['objects']:
  kind=item['type'];assert kind in ['commit','tree','blob'];raw=base64.b64decode(item['base64'],validate=True);expected=hashlib.sha1((kind+' '+str(len(raw))+'\0').encode()+raw).hexdigest();assert expected==item['sha']
  actual=subprocess.check_output(['git','hash-object','-t',kind,'-w','--stdin'],input=raw,cwd=root,text=False).decode().strip();assert actual==expected
 assert subprocess.check_output(['git','rev-parse',archive['execution_source']+'^{tree}'],cwd=root,text=True).strip()=='c162e52d0e4b0e91732a6f9e0d190cc9c3d97063'
 subprocess.run(['git','fsck','--full','--no-reflogs',archive['execution_source']],cwd=root,check=True,stdout=subprocess.DEVNULL)
 return {'status':'PASS','restored_objects':len(archive['objects']),'execution_source':archive['execution_source'],'refs_changed':False}
if __name__=='__main__':print(json.dumps(restore_history()))
