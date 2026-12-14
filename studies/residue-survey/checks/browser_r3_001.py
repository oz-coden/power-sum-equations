"""Actual serve.py + pinned Chromium: R3 observations, export, restore and rejection."""
import argparse,atexit,csv,gzip,hashlib,io,json,socket,subprocess,sys,time
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
def canonical(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--browser-executable',required=True);ap.add_argument('--output',required=True,type=Path);a=ap.parse_args();a.output.mkdir(exist_ok=True,parents=True);sock=socket.socket();sock.bind(('127.0.0.1',0));port=sock.getsockname()[1];sock.close();log=(a.output/'http.log').open('w');server=subprocess.Popen([sys.executable,'analysis/serve.py','--port',str(port)],cwd=ROOT,stdout=log,stderr=log);atexit.register(server.terminate)
 for _ in range(100):
  try:s=socket.create_connection(('127.0.0.1',port),.1);s.close();break
  except OSError:time.sleep(.03)
 base=f'http://127.0.0.1:{port}';presets=json.loads((ROOT/'research/r3-001/presets.json').read_text());m=json.loads((ROOT/'datasets/r3-001/manifest.json').read_text());entries={e['id']:e for e in m['datasets']};tables={e['id']:[json.loads(l) for l in gzip.decompress((ROOT/'datasets/r3-001'/e['path']).read_bytes()).splitlines()] for e in m['datasets']};report={'source_head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'presets':[],'mutations':[]};errors=[]
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=a.browser_executable,headless=True,args=['--no-sandbox','--disable-dev-shm-usage']);ctx=browser.new_context(viewport={'width':1440,'height':1080});page=ctx.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
  for preset in presets:
   ident=preset['id'];page.goto(base+'/analysis/r3-001-tours.html');page.locator('a[data-preset="'+ident+'"]').click();page.wait_for_function('window.observatoryReady===true',timeout=60000);assert page.locator('#error').inner_text()==''
   v=preset['view'];expected=[r for r in tables[v['dataset']] if r['record_id'] in set(preset['expected_ids'])];expected.sort(key=lambda r:tuple(int(v) if v.isdigit() else v for v in r['record_id'].split('-')));assert len(expected)==preset['expected_rows'];notice=page.locator('#plot-notice').inner_text();assert '上限による省略 0点' in notice
   with page.expect_download() as dl:page.locator('#json-export').click()
   path=a.output/(ident+'.jsonl');dl.value.save_as(path);actual=[json.loads(l) for l in path.read_text().splitlines()];assert actual==expected
   with page.expect_download() as dl:page.locator('#export').click()
   path=a.output/(ident+'.csv');dl.value.save_as(path);cr=list(csv.DictReader(io.StringIO(path.read_text())));assert len(cr)==len(expected)
   for r,c in zip(expected,cr):
    for k,value in r.items():
     text=c[k];parsed=json.loads(text) if isinstance(value,(list,dict,bool)) else int(text) if type(value) is int else float(text) if type(value) is float else None if value is None and text=='' else text;assert parsed==value,(ident,k)
   with page.expect_download() as dl:page.locator('#save-view').click()
   dl.value.save_as(a.output/(ident+'-observation.json'));saved=json.loads((a.output/(ident+'-observation.json')).read_text());assert saved['record_ids']==[r['record_id'] for r in expected];state=page.evaluate('state()');assert saved['view']==state
   href=page.locator('#raw-link').get_attribute('href');assert href and entries[v['dataset']]['path'] in href;response=page.request.get(base+'/datasets/r3-001/'+entries[v['dataset']]['path']);assert response.ok and response.body()==(ROOT/'datasets/r3-001'/entries[v['dataset']]['path']).read_bytes()
   title_ids=page.locator('#plot [data-record-id]').evaluate_all('(els)=>els.map(e=>e.dataset.recordId)');plottable=[r['record_id'] for r in expected if r.get(v['x']) is not None and r.get(v['y']) is not None];assert set(title_ids)==set(plottable) and len(title_ids)==len(plottable)
   if ident=='saturation':assert len(actual)==120 and len(title_ids)==108 and sum(r['minimum_positive_terms'] is None for r in actual)==12
   url=page.url;page.goto(url);page.wait_for_function('window.observatoryReady===true');assert page.evaluate('state()')==state and page.locator('#error').inner_text()==''
   if ident in ['period-1024','sign-splits','mixed-gain','saturation']:page.screenshot(path=str(a.output/(ident+'.png')),full_page=True)
   report['presets'].append({'id':ident,'exported_rows':len(actual),'plotted':len(title_ids),'notice':notice,'csv_jsonl_all_rows_equal':True,'restore':True,'raw_http':True})
  # Mutated data have fresh transfer hashes; rejection must be semantic.
  for kind in ['wrong fiber mass','wrong row provenance','false uniformity','wrong signed set']:
   mm=json.loads(json.dumps(m));eid='signed-wide' if kind=='wrong signed set' else mm['datasets'][0]['id'];entry=next(e for e in mm['datasets'] if e['id']==eid);rows=json.loads(json.dumps(tables[eid]))
   if kind=='wrong fiber mass':rows[0]['fiber_histogram'][0][1]='9999'
   elif kind=='wrong row provenance':rows[0]['implementation_sha']='0'*40
   elif kind=='false uniformity':rows[0]['uniform_fibers']=not rows[0]['uniform_fibers']
   else:rows[0]['residues']=[]
   raw=b''.join(canonical(r)+b'\n' for r in rows);packed=gzip.compress(raw,mtime=0);entry.update(bytes=len(raw),compressed_bytes=len(packed),sha256=hashlib.sha256(raw).hexdigest());bad=ctx.new_page()
   def route(route):
    path=urlparse(route.request.url).path
    if path.endswith('/r3-001/manifest.json'):route.fulfill(status=200,body=json.dumps(mm))
    elif path.endswith('/r3-001/'+entry['path']):route.fulfill(status=200,body=packed)
    else:route.continue_()
   bad.route('**/datasets/r3-001/*',route);bad.goto(base+'/analysis/r3-001.html');bad.wait_for_function('window.observatoryReady===true || document.getElementById("error").textContent.length>0')
   if eid!=mm['datasets'][0]['id'] and not bad.locator('#error').inner_text():bad.locator('#dataset').select_option(eid)
   bad.wait_for_function('document.getElementById("error").textContent.length>0');assert bad.locator('#tbody tr').count()==0 and bad.locator('#plot [data-record-id]').count()==0 and bad.locator('#export').is_disabled() and bad.locator('#raw-link').get_attribute('href') is None
   report['mutations'].append({'kind':kind,'hashes_rebound':True,'rejected':True,'error':bad.locator('#error').inner_text()});bad.unroute('**/datasets/r3-001/*');bad.reload();bad.wait_for_function('window.observatoryReady===true');assert bad.locator('#error').inner_text()=='';bad.close()
  assert not errors;report.update(status='PASS',browser=browser.version,real_http=True,views=len(presets),exported_rows=sum(p['exported_rows'] for p in report['presets']),page_errors=errors);browser.close()
 server.terminate();log.close();(a.output/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':'PASS','views':len(presets),'rows':report['exported_rows'],'semantic_mutations':len(report['mutations'])}))
if __name__=='__main__':main()
