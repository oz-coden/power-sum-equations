"""R3 audit response: exact HTTP mutations, cleared state, direct-save guards, races and cost."""
import argparse,copy,gzip,hashlib,json,socket,subprocess,sys,time
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from verification.r3_response_fixtures import KINDS,fixture,inputs,canonical

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--browser-executable',required=True);ap.add_argument('--output',required=True,type=Path);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=True);sock=socket.socket();sock.bind(('127.0.0.1',0));port=sock.getsockname()[1];sock.close();log=(a.output/'http.log').open('w');server=subprocess.Popen([sys.executable,'analysis/serve.py','--port',str(port)],cwd=ROOT,stdout=log,stderr=log);base=f'http://127.0.0.1:{port}';report={'head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'tree':subprocess.check_output(['git','rev-parse','HEAD^{tree}'],cwd=ROOT,text=True).strip(),'mutations':[],'normal_loads':[]};errors=[]
 for _ in range(200):
  try:s=socket.create_connection(('127.0.0.1',port),.1);s.close();break
  except OSError:time.sleep(.03)
 try:
  with sync_playwright() as p:
   browser=p.chromium.launch(executable_path=a.browser_executable,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--enable-precise-memory-info']);ctx=browser.new_context(viewport={'width':1440,'height':1080});page=ctx.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
   def ready():page.wait_for_function('window.observatoryReady===true || document.querySelector("#error").textContent.length>0',timeout=60000);assert not page.locator('#error').inner_text();assert page.evaluate('window.r3Validation.main_rows')==48040
   t=time.perf_counter();page.goto(base+'/analysis/r3-001.html');ready();report['normal_loads'].append({'seconds':time.perf_counter()-t,'js_heap_used_bytes':page.evaluate('performance.memory.usedJSHeapSize')})
   for kind in KINDS:
    m,changed,blobs,view=fixture(kind);hits=[]
    def route(route):
     name=urlparse(route.request.url).path.split('/r3-001/')[-1]
     if name in blobs:hits.append(name);route.fulfill(status=200,body=blobs[name])
     else:route.continue_()
    page.route('**/datasets/r3-001/*',route)
    # Reload the descriptor over real HTTP, through the actual current dataset loader.
    page.evaluate('async v=>{manifest=await (await fetch(DATA_ROOT+"manifest.json")).json();document.querySelector("#dataset").value=v.dataset;return loadDataset(v)}',view)
    page.wait_for_function('document.querySelector("#error").textContent.length>0',timeout=60000);error=page.locator('#error').inner_text();assert 'manifest.json' in hits
    assert page.evaluate('snapshot===null && window.r3Validation===null') and page.locator('#tbody tr').count()==0 and page.locator('#plot [data-record-id]').count()==0 and page.locator('#raw-link').get_attribute('href') is None
    for ident in ['export','json-export','save-view']:assert page.locator('#'+ident).is_disabled()
    # Disabled controls must also be guarded when their event functions are called directly.
    count=page.evaluate('()=>{let n=0;const old=download;download=()=>n++;for(const id of ["export","json-export","save-view"])document.getElementById(id).onclick();download=old;return n}');assert count==0
    assert not any(w in error for w in ['artifact hash','compressed bytes']),error
    d=a.output/kind.replace(' ','-');d.mkdir(exist_ok=True)
    for name,b in blobs.items():(d/name).write_bytes(b)
    (d/'view.json').write_bytes(canonical(view));(d/'rejection.json').write_text(json.dumps({'error':error,'hashes_rebound':True,'http_transfers':hits,'direct_save_calls':count},ensure_ascii=False,indent=2))
    if kind in ['empty sum','threshold 1 to 2','other degree profile','signed row missing','saturation dataset missing','degree 99']:page.screenshot(path=str(d/'rejected.png'),full_page=True)
    page.unroute('**/datasets/r3-001/*');t=time.perf_counter();page.goto('about:blank');page.goto(base+'/analysis/r3-001.html');ready();report['normal_loads'].append({'seconds':time.perf_counter()-t,'js_heap_used_bytes':page.evaluate('performance.memory.usedJSHeapSize')});report['mutations'].append({'kind':kind,'rejected':True,'error':error,'old_snapshot_cleared':True,'direct_exports_blocked':True,'normal_reload_recovers':True,'hashes_rebound':True})
   # A delayed old dataset body must not commit after a later dataset/selection.
   pending=[];first='power-wide-01'
   def delayed(route):pending.append(route)
   page.route('**/datasets/r3-001/'+first+'.jsonl.gz',delayed);page.evaluate('()=>{document.querySelector("#dataset").value="power-wide-01";window.r3OldLoad=loadDataset()}');page.wait_for_function('snapshot===null');
   for _ in range(100):
    if pending:break
    page.wait_for_timeout(10)
   assert pending;page.evaluate('()=>{document.querySelector("#dataset").value="signed-wide";return loadDataset()}');assert page.evaluate('snapshot.entry.id')=='signed-wide';m,tables=inputs();e=next(e for e in m['datasets'] if e['id']==first)
   for route in pending:route.fulfill(status=200,body=(ROOT/'datasets/r3-001'/e['path']).read_bytes())
   page.evaluate('window.r3OldLoad');assert page.evaluate('snapshot.entry.id')=='signed-wide';assert page.locator('#error').inner_text()=='';page.unroute('**/datasets/r3-001/'+first+'.jsonl.gz')
   # Exact profiles are acquired at the barrier; later selections perform no pool request.
   page.locator('#dataset').select_option('power-wide-00');page.wait_for_function('snapshot?.entry.id==="power-wide-00"');requests=[];page.route('**/datasets/r3-001/image-pool.jsonl.gz',lambda r:(requests.append(r.request.url),r.abort()))
   for ident in ['R3P-1001-1','R3P-1001-2','R3P-1001-1']:
    page.evaluate('id=>viewDetail(rows.find(r=>r.record_id===id))',ident);text=json.loads(page.locator('#detail').inner_text());assert text['record']['record_id']==ident and text['exact_image_and_fibers']['record_id']==ident.replace('R3P','R3I')
   assert not requests;report.update(status='PASS',browser=browser.version,real_http=True,page_errors=errors,semantic_mutations=len(KINDS),old_response_discarded=True,post_barrier_profile_requests=0);assert not errors;browser.close()
 finally:server.terminate();server.wait();log.close();(a.output/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({'status':report['status'],'semantic_mutations':len(report['mutations']),'normal_loads':len(report['normal_loads'])}))
if __name__=='__main__':main()
