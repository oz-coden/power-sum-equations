#!/usr/bin/env python3
"""Real-HTTP tours of unchanged Observatory; build or verify hash-bound views."""
import argparse,functools,http.server,json,threading,time,urllib.parse
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
PRESETS=ROOT/'research/phase-5/view-presets.json'
PLANS=[
 ('prime-gcd',4,'power-images-00',{'modulus_kind':'prime'},'scatter','prime_gcd','residue_count','modulus','','既知公式とgcd','素数法に限定。法が異なる点の像数は(p−1)の効果も含む。'),
 ('prime-power',4,'power-images-00',{'modulus_kind':'prime_power'},'heatmap','n','modulus','residue_count','','素数冪の像数','次数0は正次数公式から分離して読む。選択行から正確なimageとfiberへ逆引きできる。'),
 ('signed-cubes',4,'signed-reach',{'n':'3','modulus':'9'},'line','k','residue_count','p','q','法9の符号分割','同じ(k,q)はp=k−qで一意。局所飽和は大域可解性ではない。'),
 ('squares-difference',4,'constant-images-m2',{'p':'1','q':'1','H':'7'},'scatter','c','count','minimum_height','','平方差の原像数','2 mod4の欠落は既知障害。存在行のみのdatasetなので欠落行と未調査を混同しない。'),
 ('cubic-window',4,'constant-window',{'n':'3','p':'1','q':'3','H':'5'},'line','c','count','H','','有限高さの零件を確認','count=0を含む指定定数窓。H5不発を大域非存在にしない。'),
 ('image-growth',3,'image-growth',{'n':'3','p':'2','q':'1'},'line','H','distinct_constants','k','','高さと定数像の成長','高さの包含関係があるデータであり独立標本ではない。'),
 ('minimum-height',3,'constant-fibers',{'n':'3','p':'2','q':'1','H':'6'},'scatter','c','minimum_height','count','','最小高さと多重度','全非負有限箱を調査した範囲での最小高さ。述語を後付けした最小値へ読み替えない。'),
 ('costs',4,'cost-validation',{'n':'17','p':'3','q':'1','H':'5'},'scatter','reduction_approx','total_seconds','peak_python_bytes','algorithm','削減率と総費用','反復が重なる。枝刈り率は高速性の保証ではない。秒・Python peak bytesは保存時の環境に依存。'),
 ('inverse',4,'inverse-validation',{'n':'64','p':'3','q':'1','H':'5'},'scatter','output_bits','inverse_seconds','input_bits','task','高次数の逆問題','decision/any/all/count/minimumを分ける。実測は問題固有の下界や一方向性を証明しない。'),
 ('fiber-frequency',3,'fiber-frequency',{'n':'2','p':'2','q':'1','H':'6'},'line','fiber_size','constants_with_size','k','','原像数の頻度分布','Yはその原像数を持つ定数の個数。タプルを一様に選ぶ分布とは異なる。'),
]
class Quiet(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--browser-executable',required=True);ap.add_argument('--output',required=True,type=Path);ap.add_argument('--write-presets',action='store_true');a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=True)
 server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}';errors=[];results=[];presets=[];start=time.perf_counter()
 old=None if a.write_presets else json.loads(PRESETS.read_text())
 try:
  with sync_playwright() as p:
   browser=p.chromium.launch(executable_path=a.browser_executable,headless=True,args=['--no-sandbox','--no-zygote','--disable-dev-shm-usage']);page=browser.new_page(viewport={'width':1440,'height':1080});page.on('pageerror',lambda e:errors.append(str(e)))
   for ident,phase,dataset,filters,chart,x,y,z,series,title,warning in PLANS:
    page.goto(base+f'/analysis/?phase={phase}');page.wait_for_function('window.observatoryReady===true');assert page.locator('#error').inner_text()==''
    page.locator('#dataset').select_option(dataset);page.wait_for_function('(id)=>document.getElementById("description").textContent.startsWith(id)',arg=dataset)
    page.locator('#reset').click()
    for k,v in filters.items():page.locator(f'[data-filter="{k}"]').select_option(v)
    for k,v in [('chart',chart),('x',x),('y',y),('z',z),('series',series)]:
     control=page.locator('#'+k)
     if not control.is_disabled():control.select_option(v)
    assert page.locator('#error').inner_text()==''
    expected=page.evaluate('state()');assert page.locator('#tbody tr').count()>0
    # A selected record is explicitly bound and a whole-dataset view is retained.
    page.locator('#tbody tr').first.click();view=page.evaluate('state()');url=f'../analysis/?phase={phase}#'+urllib.parse.quote(json.dumps(view,ensure_ascii=False,separators=(',',':')),safe='')
    count=page.locator('#row-count').inner_text();notice=page.locator('#plot-notice').inner_text();assert '上限による省略 0点' in notice
    preset={'id':ident,'phase':phase,'title':title,'warning':warning,'view':view,'url':url,'expected_row_count_text':count,'source_records':'exact source rows, not synthetic plotting points'}
    if old is not None:
     saved=next(v for v in old['presets'] if v['id']==ident)
     # Existing saved view is replayed independently of controls used above.
     assert saved['view']==view and saved['expected_row_count_text']==count
     url=saved['url']
    page.goto(base+'/research/'+url if url.startswith('../analysis') is False else base+'/analysis/'+url.split('../analysis/',1)[1]);page.wait_for_function('window.observatoryReady===true');assert page.locator('#error').inner_text()=='';assert page.evaluate('state()')==view
    with page.expect_download() as dl:page.locator('#save-view').click()
    dl.value.save_as(a.output/(ident+'-observation.json'));observation=json.loads((a.output/(ident+'-observation.json')).read_text());assert observation['view']==view and observation['record_ids']
    with page.expect_download() as dl:page.locator('#json-export').click()
    path=a.output/(ident+'.jsonl');dl.value.save_as(path);rows=[json.loads(s) for s in path.read_text().splitlines()];assert len(rows)==len(observation['record_ids']);assert [r['record_id'] for r in rows]==observation['record_ids'];assert view['selected_record_id'] in observation['record_ids']
    assert page.locator('#raw-link').get_attribute('href')
    if ident in ['prime-power','squares-difference']:page.screenshot(path=str(a.output/(ident+'.png')),full_page=True)
    results.append({'id':ident,'dataset':dataset,'phase':phase,'export_rows':len(rows),'selected_record_id':view['selected_record_id'],'provenance':view['provenance'],'plot_notice':notice,'view_restore':'PASS','raw_lookup':'PASS','observation_export':'PASS'})
    presets.append(preset)
   if a.write_presets:PRESETS.write_text(json.dumps({'schema_version':'5','viewer_version':'3','presets':presets,'scope':'curated finite views; no mathematical-independence or novelty claim'},ensure_ascii=False,indent=2)+'\n')
   else:
    page.goto(base+'/analysis/tours.html');page.wait_for_function('window.toursReady===true');assert page.locator('a[data-tour]').count()==len(PLANS);assert not page.locator('#error').inner_text()
   version=browser.version;browser.close()
 finally:server.shutdown()
 assert not errors
 result={'status':'PASS','assessment':'implementation-owner browser verification, not independent audit','browser':version,'real_http':True,'wall_seconds':time.perf_counter()-start,'presets':results,'page_errors':errors};(a.output/'browser-report.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':'PASS','views':len(results),'exported_rows':sum(r['export_rows'] for r in results),'seconds':result['wall_seconds']}))
if __name__=='__main__':main()
