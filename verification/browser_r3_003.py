"""Four new observation settings on the unchanged, mathematically verified UI."""
import argparse,atexit,gzip,json,socket,subprocess,sys,time
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--browser-executable',required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=True);s=socket.socket();s.bind(('127.0.0.1',0));port=s.getsockname()[1];s.close();server=subprocess.Popen([sys.executable,'analysis/serve.py','--port',str(port)],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);atexit.register(lambda:server.poll() is None and server.terminate())
 for _ in range(100):
  try:
   with socket.create_connection(('127.0.0.1',port),timeout=.1):break
  except OSError:time.sleep(.05)
 report={'status':'PASS','real_http':True,'views':[],'page_errors':[],'head_sha':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()};presets=json.loads((ROOT/'research/r3-003/presets.json').read_text())
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=a.browser_executable,headless=True,args=['--no-sandbox','--disable-dev-shm-usage']);page=browser.new_page(viewport={'width':1440,'height':1000});page.on('pageerror',lambda e:report['page_errors'].append(str(e)))
  for p in presets:
   page.goto(f'http://127.0.0.1:{port}/analysis/r3-003-tours.html');page.locator('a[data-preset="'+p['id']+'"]').click();page.wait_for_function('window.observatoryReady===true',timeout=60000);assert page.locator('#error').inner_text()=='' and page.evaluate('window.r32Validation.status')=='PASS';state=page.evaluate('state()');assert state==p['view'],(p['id'],state,p['view'])
   with page.expect_download() as dl:page.locator('#json-export').click()
   path=a.output/(p['id']+'.jsonl');dl.value.save_as(path);rs=[json.loads(l) for l in path.read_text().splitlines()];assert len(rs)==p['expected_rows'] and sorted(r['record_id'] for r in rs)==p['expected_ids']
   m=json.loads((ROOT/'datasets/r3-002/manifest.json').read_text());e=next(e for e in m['datasets'] if e['id']==state['dataset']);expected={r['record_id']:r for r in [json.loads(l) for l in gzip.decompress((ROOT/'datasets/r3-002'/e['path']).read_bytes()).splitlines()] if r['record_id'] in p['expected_ids']};assert {r['record_id']:r for r in rs}==expected
   detail=json.loads(page.locator('#detail').inner_text());assert detail['record']==expected[state['selected_record_id']]
   assert int(detail['exact_image_and_fibers']['m'])==int(p['view']['filters']['m']) and int(detail['exact_image_and_fibers']['modulus'])==int(p['view']['filters']['modulus'])
   with page.expect_download() as dl:page.locator('#save-view').click()
   path=a.output/(p['id']+'-observation.json');dl.value.save_as(path);saved=json.loads(path.read_text());assert saved['view']==state and saved['experiment_validation']['status']=='PASS'
   url=page.url;page.goto(url);page.wait_for_function('window.observatoryReady===true',timeout=60000);assert page.evaluate('state()')==state
   assert set(page.locator('#plot [data-record-id]').evaluate_all('(a)=>a.map(e=>e.dataset.recordId)'))==set(expected)
   report['views'].append({'id':p['id'],'rows':len(rs),'exact_export':True,'restore':True,'profile_subject':True,'notice':page.locator('#plot-notice').inner_text()})
   if p['id']=='counterexample-window':page.screenshot(path=str(a.output/'counterexample-window.png'),full_page=True)
  assert not report['page_errors'];report['browser']=browser.version;browser.close()
 server.terminate();server.wait(timeout=5);(a.output/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps(report,ensure_ascii=False))
if __name__=='__main__':main()
