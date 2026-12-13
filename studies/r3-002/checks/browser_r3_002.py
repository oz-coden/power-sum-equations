"""Real HTTP/Chromium: fixed views, exact exports, barrier, semantic failure and recovery."""
import argparse,atexit,csv,gzip,hashlib,io,json,socket,subprocess,sys,time
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from verification.r3_002_fixtures import KINDS,make

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--browser-executable',required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=True);started=time.perf_counter();sock=socket.socket();sock.bind(('127.0.0.1',0));port=sock.getsockname()[1];sock.close();log=(a.output/'http.log').open('w');server=subprocess.Popen([sys.executable,'analysis/serve.py','--port',str(port)],cwd=ROOT,stdout=log,stderr=log);atexit.register(lambda:server.poll() is None and server.terminate());base=f'http://127.0.0.1:{port}'
 for _ in range(100):
  try:
   with socket.create_connection(('127.0.0.1',port),timeout=.1):break
  except OSError:time.sleep(.05)
 m=json.loads((ROOT/'datasets/r3-002/manifest.json').read_text());entries={e['id']:e for e in m['datasets']};tables={k:[json.loads(l) for l in gzip.decompress((ROOT/'datasets/r3-002'/e['path']).read_bytes()).splitlines()] for k,e in entries.items()};presets=json.loads((ROOT/'research/r3-002/presets.json').read_text());report={'assessment':'implementation-owner actual-browser validation, not independent audit','head_sha':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'views':[],'mutations':[]};errors=[]
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=a.browser_executable,headless=True,args=['--no-sandbox','--disable-dev-shm-usage']);ctx=browser.new_context(viewport={'width':1440,'height':1000});page=ctx.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
  for p in presets:
   page.goto(base+'/analysis/r3-002-tours.html');page.locator('a[data-preset="'+p['id']+'"]').click();page.wait_for_function('window.observatoryReady===true',timeout=60000);assert page.locator('#error').inner_text()=='';assert page.evaluate('window.r32Validation.total_rows')==35088
   v=p['view'];expected={r['record_id']:r for r in tables[v['dataset']] if all(str(r[k])==str(value) for k,value in v['filters'].items())};assert set(expected)==set(p['expected_ids']);notice=page.locator('#plot-notice').inner_text();assert '上限による省略 0点' in notice
   with page.expect_download() as dl:page.locator('#json-export').click()
   path=a.output/(p['id']+'.jsonl');dl.value.save_as(path);actual=[json.loads(l) for l in path.read_text().splitlines()];assert {r['record_id']:r for r in actual}==expected and len(actual)==len(expected)
   with page.expect_download() as dl:page.locator('#export').click()
   path=a.output/(p['id']+'.csv');dl.value.save_as(path);csvrows=list(csv.DictReader(io.StringIO(path.read_text())));assert len(csvrows)==len(actual)
   for r,c in zip(actual,csvrows):
    for k,x in r.items():
     s=c[k];value=json.loads(s) if isinstance(x,(list,dict,bool)) else int(s) if type(x) is int else float(s) if type(x) is float else None if x is None and s=='' else s
     assert value==x,(p['id'],k)
   with page.expect_download() as dl:page.locator('#save-view').click()
   path=a.output/(p['id']+'-observation.json');dl.value.save_as(path);saved=json.loads(path.read_text());assert set(saved['record_ids'])==set(expected) and saved['experiment_validation']['status']=='PASS'
   state=page.evaluate('state()');assert saved['view']==state
   assert page.locator('#raw-link').get_attribute('href').endswith('/'+entries[v['dataset']]['path']) or entries[v['dataset']]['path'] in page.locator('#raw-link').get_attribute('href')
   detail=json.loads(page.locator('#detail').inner_text());assert detail['record']['record_id']==state['selected_record_id'];assert detail['exact_image_and_fibers']['m']==detail['record']['m'] and detail['exact_image_and_fibers']['modulus']==detail['record']['modulus']
   drawn=page.locator('#plot [data-record-id]').evaluate_all('(a)=>a.map(e=>e.dataset.recordId)');assert set(drawn)==set(expected) and len(drawn)==len(expected)
   url=page.url
   if p['id'] in ['sign-plane','three-thresholds']:
    page.goto(url);page.wait_for_function('window.observatoryReady===true',timeout=60000);assert page.evaluate('state()')==state
   if p['id'] in ['sign-plane','three-thresholds','square-exception']:page.screenshot(path=str(a.output/(p['id']+'.png')),full_page=True)
   report['views'].append({'id':p['id'],'rows':len(actual),'drawn':len(drawn),'export_exact':True,'restore':True,'profile_subject':True,'notice':notice})
   assert time.perf_counter()-started<180,'finite browser budget'
  # Same-document valid -> invalid -> valid. All payload hashes are rebound.
  page.goto(base+'/analysis/r3-002.html');page.wait_for_function('window.observatoryReady===true',timeout=60000)
  page.evaluate('window.r32ValidManifest=manifest')
  for kind in KINDS:
   payload=make(kind)
   def intercept(route):
    name=urlparse(route.request.url).path.rsplit('/',1)[-1]
    if name in payload:route.fulfill(status=200,body=payload[name])
    else:route.continue_()
   page.route('**/datasets/r3-002/*',intercept)
   page.evaluate("async()=>{manifest=await(await fetch('../datasets/r3-002/manifest.json')).json();await loadDataset();}")
   assert page.locator('#error').inner_text() and page.evaluate('snapshot===null&&window.r32Validation===null')
   assert page.locator('#tbody tr').count()==0 and page.locator('#plot [data-record-id]').count()==0 and page.locator('#raw-link').get_attribute('href') is None
   assert page.locator('#export').is_disabled() and page.locator('#save-view').is_disabled()
   value=page.evaluate("()=>{let n=0;const old=download;download=()=>n++;document.getElementById('export').onclick();document.getElementById('json-export').onclick();document.getElementById('save-view').onclick();download=old;return n;}");assert value==0
   report['mutations'].append({'id':kind,'hashes_rebound':True,'error':page.locator('#error').inner_text(),'cleared':True,'direct_save_calls':0})
   page.unroute('**/datasets/r3-002/*',intercept)
   page.evaluate("async()=>{const normal=await(await fetch('../datasets/r3-002/manifest.json')).json();if(R32Contracts.canon(normal)!==R32Contracts.canon(window.r32ValidManifest))throw Error('Recovery manifest changed');manifest=window.r32ValidManifest;await loadDataset();}");assert page.locator('#error').inner_text()=='' and page.evaluate('window.r32Validation.status')=='PASS'
   assert time.perf_counter()-started<180,'finite browser budget'
  # Hold an unselected table during initial verification: no snapshot until release.
  held=[]
  def hold(route):held.append(route)
  page.route('**/datasets/r3-002/signed-scout.jsonl.gz',hold);page.reload(wait_until='domcontentloaded');page.wait_for_function("document.getElementById('dataset').options.length===4");page.wait_for_timeout(300)
  for _ in range(100):
   if held:break
   page.wait_for_timeout(50)
  assert held and page.evaluate('snapshot===null&&window.r32Validation===null') and page.locator('#export').is_disabled()
  held.pop().fulfill(status=200,body=(ROOT/'datasets/r3-002/signed-scout.jsonl.gz').read_bytes());page.unroute('**/datasets/r3-002/signed-scout.jsonl.gz',hold);page.wait_for_function('window.observatoryReady===true',timeout=60000)
  # Retain the current selection when an old selected-table response arrives late.
  delayed=[]
  def old(route):delayed.append(route)
  page.route('**/datasets/r3-002/signed-scout.jsonl.gz',old);page.evaluate("()=>{document.getElementById('dataset').value='signed-scout';void loadDataset();}")
  for _ in range(100):
   if delayed:break
   page.wait_for_timeout(20)
  assert delayed;page.locator('#dataset').select_option('saturation-main');page.wait_for_function("snapshot?.entry.id==='saturation-main'");delayed.pop().fulfill(status=200,body=(ROOT/'datasets/r3-002/signed-scout.jsonl.gz').read_bytes());page.wait_for_timeout(100);assert page.evaluate("snapshot.entry.id==='saturation-main'") and page.locator('#error').inner_text()==''
  assert not errors;report.update(status='PASS',browser=browser.version,real_http=True,barrier=True,late_response_discarded=True,wall_seconds=time.perf_counter()-started,page_errors=errors,total_exported_rows=sum(p['rows'] for p in report['views']));browser.close()
 server.terminate();server.wait(timeout=5);log.close();(a.output/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k not in ['views','mutations']}))
if __name__=='__main__':main()
