"""Actual local HTTP/Chromium: both historical and current boundary versions."""
import argparse,atexit,copy,hashlib,json,socket,subprocess,sys,time
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
def canon(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def fixture(kind):
 m=json.loads((ROOT/'datasets/r4-001/manifest.json').read_text());l=json.loads((ROOT/m['artifacts']['layer']['path']).read_text());f=json.loads((ROOT/m['artifacts']['finite']['path']).read_text());s=json.loads((ROOT/m['artifacts']['solutions']['path']).read_text())
 if kind=='negative witness':l['updates'][0]['witness'][1][0]='-14'
 elif kind=='numeric witness':l['updates'][0]['witness'][0][0]=34
 elif kind=='boolean Subject':l['updates'][0]['subject']['equation']['p']=True
 elif kind=='wrong Subject':l['updates'][0]['subject']['equation']['c']='-4'
 elif kind=='wrong parent':l['updates'][0]['parent_id']='unknown'
 elif kind=='missing update':l['updates'].pop()
 elif kind=='unrelated cell':l['updates'][1]['record_id']='P4-finite-boundaries-000000'
 elif kind=='wrong swap':l['updates'][1]['transformation']['source_node']='R4-001:provided'
 elif kind=='wrong permutation':l['updates'][0]['transformation']['negative_indices']=[0,1,2]
 elif kind=='false minimum':l['updates'][0]['minimum_height']='33'
 elif kind=='global count':l['updates'][0]['global_count']['upper']='6'
 elif kind=='missing ordering':s['ordered_solutions'].pop();f['solutions']=copy.deepcopy(s)
 elif kind=='inconsistent solution height':s['height']='33';f['solutions']=copy.deepcopy(s)
 elif kind=='false complete finite result':f['guarantees']['ordered_count_H33']='1';l['roots'][1]['guarantees']=copy.deepcopy(f['guarantees'])
 elif kind=='false node tally':l['history']['total_history_nodes']=2288
 elif kind=='wrong tally':l['counts']['r4-001']['yes']=250
 elif kind=='old source SHA':l['implementation_sha']='0'*40
 elif kind=='parent layer hash':m['binding']['parent']['sha256']='0'*64;l['parent']=copy.deepcopy(m['binding']['parent']);m['input_hash']=sha(canon(m['binding']));l['input_hash']=f['input_hash']=m['input_hash']
 else:raise ValueError(kind)
 blobs={};data=canon(f);m['artifacts']['finite'].update(bytes=len(data),sha256=sha(data));l['finite_evidence']=copy.deepcopy(m['artifacts']['finite']);l['roots'][1]['evidence']=copy.deepcopy(m['artifacts']['finite']);blobs[m['artifacts']['finite']['path']]=data
 for key,doc in [('solutions',s),('layer',l)]:
  data=canon(doc);m['artifacts'][key].update(bytes=len(data),sha256=sha(data));blobs[m['artifacts'][key]['path']]=data
 blobs['datasets/r4-001/manifest.json']=canon(m);return blobs

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--browser-executable',required=True);ap.add_argument('--output',required=True,type=Path);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=True)
 sock=socket.socket();sock.bind(('127.0.0.1',0));port=sock.getsockname()[1];sock.close();log=(a.output/'http.log').open('w');server=subprocess.Popen([sys.executable,'analysis/serve.py','--port',str(port)],cwd=ROOT,stdout=log,stderr=log);atexit.register(server.terminate)
 for _ in range(200):
  try:s=socket.create_connection(('127.0.0.1',port),.1);s.close();break
  except OSError:time.sleep(.02)
 url=f'http://127.0.0.1:{port}/analysis/r4-001.html';errors=[];report={'assessment':'implementation-owner real-browser checks, not independent audit','source_head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'transport':'actual analysis/serve.py loopback HTTP','cells':[],'mutations':[]}
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=a.browser_executable,headless=True,args=['--no-sandbox','--disable-dev-shm-usage']);ctx=browser.new_context(viewport={'width':1440,'height':1080});page=ctx.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.goto(url);page.wait_for_function('window.r4Ready===true',timeout=60000);assert page.locator('#error').inner_text()=='';assert '存在 252 / 非存在 320 / 研究内未判定 0' in page.locator('#totals').inner_text()
  parent=json.loads((ROOT/'datasets/phase-4/boundary-guarantees.json').read_text());old={c['record_id']:c for c in parent['cells']};updates=json.loads((ROOT/'datasets/r4-001/boundary-overlay.json').read_text())['updates'];changed={u['record_id']:u for u in updates}
  for n in [2,3,4,6]:
   page.locator('#degree').select_option(str(n))
   for c in range(-5,6):
    page.locator('#constant').select_option(str(c))
    for positive in range(4):
     for negative in range(4):
      td=page.locator('#map tr').nth(positive+1).locator('td').nth(negative)
      if positive+negative>4:assert td.inner_text()=='—';continue
      td.click();cell=json.loads(page.locator('#detail').inner_text());rid=cell['record_id'];assert cell['subject']==old[rid]['subject'] and cell['initial_box']==old[rid]['initial_box'];expected=old[rid]['stages']+([changed[rid]] if rid in changed else []);assert cell['stages']==expected;assert page.locator('#timeline section').count()==len(expected);assert rid in page.locator('#raw').get_attribute('href');report['cells'].append(cell)
  assert len(report['cells'])==572
  for c,positive,negative,name in [('4',1,3,'witness'),('-4',3,1,'exchange')]:
   page.locator('#degree').select_option('3');page.locator('#constant').select_option(c);page.locator('#map tr').nth(positive+1).locator('td').nth(negative).click();text=page.locator('#timeline').inner_text();assert 'H20' in text and '34' in text and 'R4-001' in text;assert page.locator('#timeline section').count()==4;page.screenshot(path=str(a.output/(name+'.png')),full_page=True)
  # Historical mode must be functional even if the new manifest is unavailable.
  page.route('**/datasets/r4-001/manifest.json',lambda r:r.fulfill(status=503,body='unavailable'));page.locator('#version').select_option('phase5');page.wait_for_function('window.r4Ready===true');assert '存在 250 / 非存在 320 / 研究内未判定 2' in page.locator('#totals').inner_text();assert all(len(c['stages'])==3 for c in page.evaluate('window.r4Snapshot.cells'));page.screenshot(path=str(a.output/'historical.png'),full_page=True)
  page.locator('#version').select_option('current');page.wait_for_function("document.getElementById('error').textContent.length>0");assert page.evaluate('window.r4Snapshot') is None and page.locator('#map td').count()==0 and page.locator('#raw').get_attribute('href') is None;page.unroute('**/datasets/r4-001/manifest.json');page.locator('#reload').click();page.wait_for_function('window.r4Ready===true');assert page.locator('#error').inner_text()==''
  kinds=['negative witness','numeric witness','boolean Subject','wrong Subject','wrong parent','missing update','unrelated cell','wrong swap','wrong permutation','false minimum','global count','missing ordering','inconsistent solution height','false complete finite result','false node tally','wrong tally','old source SHA','parent layer hash']
  for kind in kinds:
   blobs=fixture(kind);bad=ctx.new_page();bad.on('pageerror',lambda e:errors.append(str(e)))
   def handler(route):
    path=urlparse(route.request.url).path.lstrip('/')
    if path in blobs:route.fulfill(status=200,body=blobs[path])
    else:route.continue_()
   bad.route('**/*',handler);bad.goto(url);bad.wait_for_function("document.getElementById('error').textContent.length>0",timeout=60000);assert bad.evaluate('window.r4Ready') is False;assert bad.evaluate('window.r4Snapshot') is None;assert bad.locator('#map td').count()==0 and bad.locator('#timeline section').count()==0 and bad.locator('#raw').get_attribute('href') is None;report['mutations'].append({'kind':kind,'rejected':True,'error':bad.locator('#error').inner_text()});bad.close()
  assert not errors;report.update(status='PASS',browser=browser.version,page_errors=errors,versions=['phase5','current'],restored_after_error=True);browser.close()
 server.terminate();log.close();(a.output/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':'PASS','cells':572,'semantic_mutations':len(kinds),'versions':2,'source_head':report['source_head']}))
if __name__=='__main__':main()
