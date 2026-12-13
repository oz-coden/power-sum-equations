#!/usr/bin/env python3
"""Optional real HTTP/browser checks of actual Phase 4 data. No production service."""
import argparse,functools,http.server,json,threading,time
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args):pass

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--browser-executable',required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=True);errors=[];t=time.perf_counter()
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(ROOT)));thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();base=f'http://127.0.0.1:{server.server_port}/analysis/?phase=4'
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=a.browser_executable,headless=True,args=['--no-sandbox','--single-process','--no-zygote','--disable-dev-shm-usage']);page=browser.new_page(viewport={'width':1440,'height':1080});page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(base);page.wait_for_function('window.observatoryReady===true');assert page.locator('#error').inner_text()==''
        firstload=time.perf_counter()-t;assert page.locator('[data-filter=modulus_kind]').input_value()=='prime_power';assert page.locator('#chart').input_value()=='heatmap'
        page.wait_for_function("document.getElementById('detail').textContent.includes('exact_image_and_fibers')");detail=json.loads(page.locator('#detail').inner_text());assert sum(int(v) for r,v in detail['exact_image_and_fibers']['fibers'])==detail['record']['modulus']
        assert '上限による省略 0点' in page.locator('#plot-notice').inner_text();page.screenshot(path=str(a.output/'residue-heatmap.png'),full_page=True)
        page.locator('[data-filter=n]').select_option('6');assert page.locator('#plot rect.point').count()>0
        page.locator('#tbody tr').first.click();page.wait_for_function("JSON.parse(document.getElementById('detail').textContent).record?.n===6")
        savedurl=page.url
        with page.expect_download() as dl:page.locator('#save-view').click()
        dl.value.save_as(a.output/'residue-observation.json');memo=json.loads((a.output/'residue-observation.json').read_text());assert memo['provenance']['schema_version']=='4'
        page.goto(savedurl);page.wait_for_function('window.observatoryReady===true');assert page.locator('[data-filter=n]').input_value()=='6';assert not page.locator('#save-view').is_disabled()
        page.locator('#reset').click();page.locator('#chart').select_option('histogram');page.locator('#x').select_option('residue_count');assert '集計対象 6464行 / 抽出 6464行' in page.locator('#plot-notice').inner_text()
        page.locator('#dataset').select_option('constant-images-m2');page.wait_for_function("document.getElementById('description').textContent.startsWith('constant-images-m2')");page.locator('[data-filter=p]').select_option('1');page.locator('[data-filter=q]').select_option('1');page.locator('[data-filter=H]').select_option('7');page.locator('#chart').select_option('scatter');page.locator('#x').select_option('c');page.locator('#y').select_option('count')
        with page.expect_download() as dl:page.locator('#json-export').click()
        dl.value.save_as(a.output/'square-difference.jsonl');export=[json.loads(s) for s in (a.output/'square-difference.jsonl').read_text().splitlines()];assert all(int(r['c'])%4!=2 for r in export);assert len(export)>0
        page.screenshot(path=str(a.output/'square-difference.png'),full_page=True)
        page.locator('#dataset').select_option('inverse-validation');page.wait_for_function("document.getElementById('description').textContent.startsWith('inverse-validation')");page.locator('[data-filter=n]').select_option('64');page.locator('#cmin').fill(str(2**53+1));page.locator('#tbody tr').first.click();big=json.loads(page.locator('#detail').inner_text());assert type(big['c']) is str and int(big['c'])>2**53
        page.locator('#cmin').fill('NaN');assert page.locator('#save-view').is_disabled();assert page.locator('#error').inner_text();page.locator('#cmin').fill('')
        page.goto(base.split('/analysis/')[0]+'/analysis/boundary.html');page.wait_for_function('window.boundaryReady===true');assert '存在 250 / 非存在 320 / 今回未判定 2' in page.locator('#totals').inner_text();assert page.locator('#error').inner_text()=='';page.locator('#constant').select_option('-5');page.locator('#map td').filter(has_text='≥1').first.click();assert 'refinement' in page.locator('#detail').inner_text();page.screenshot(path=str(a.output/'boundary-guarantees.png'),full_page=True)
        heap=page.context.new_cdp_session(page).send('Runtime.getHeapUsage');version=browser.version;assert not errors;browser.close()
    server.shutdown();result={'status':'PASS','browser':version,'transport':'real local HTTP; actual generated gzip datasets','first_load_seconds':firstload,'wall_seconds':time.perf_counter()-t,'js_heap_bytes':heap,'checks':['default uncropped prime-power heatmap','verified lazy image/fiber lookup','filter and axis changes','hash-bound view restore','full6464-row exact frequency aggregation','square-difference local obstruction','exact export','greater-than2^53 preservation','invalid save disabled','updated boundary guarantees with raw provenance'],'page_errors':errors};(a.output/'browser-report.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':main()
