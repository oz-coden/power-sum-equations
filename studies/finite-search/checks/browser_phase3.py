#!/usr/bin/env python3
"""Optional real-browser UI smoke checks. Requires Playwright and Chromium.

Run the local analysis/serve.py first; this test does not start paid services.
"""
import argparse,json,mimetypes,gzip
from urllib.parse import urlparse
from pathlib import Path
from playwright.sync_api import sync_playwright

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--url',default='http://127.0.0.1:8765/analysis/');ap.add_argument('--output',type=Path,required=True);ap.add_argument('--browser-executable');ap.add_argument('--route-local-files',action='store_true');a=ap.parse_args()
    a.output.mkdir(parents=True,exist_ok=True);errors=[]
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=a.browser_executable,headless=True,args=['--no-sandbox','--single-process','--no-zygote','--disable-dev-shm-usage','--allow-file-access-from-files'])
        page=browser.new_page(viewport={'width':1440,'height':1120},device_scale_factor=1)
        if a.route_local_files:
            root=Path(__file__).resolve().parents[1]
            def serve(route):
                path=(root/urlparse(route.request.url).path.lstrip('/')).resolve()
                if path.is_dir():path=path/'index.html'
                if not path.is_relative_to(root) or not path.exists():route.fulfill(status=404,body='missing');return
                route.fulfill(body=path.read_bytes(),content_type=mimetypes.guess_type(path)[0] or 'application/octet-stream')
            page.route(urlparse(a.url).scheme+'://'+urlparse(a.url).netloc+'/**',serve)
        page.on('pageerror',lambda e:errors.append(str(e)));page.goto(a.url);page.wait_for_function('window.observatoryReady === true')
        assert page.locator('#error').inner_text()==''
        page.locator('[data-filter=n]').select_option('2');page.locator('[data-filter=p]').select_option('1');page.locator('[data-filter=q]').select_option('1');page.locator('[data-filter=H]').select_option('6')
        assert page.locator('#row-count').inner_text().startswith('39 /')
        page.locator('#tbody tr').first.click();detail=json.loads(page.locator('#detail').inner_text());assert detail['n']==2 and detail['p']==detail['q']==1
        assert detail['record_id'] in page.locator('#raw-link').inner_text()
        page.locator('#chart').select_option('line');page.locator('#scale').select_option('log');assert page.locator('#plot circle').count()>0
        page.locator('#scale').select_option('linear');page.locator('#chart').select_option('histogram');assert page.locator('#plot rect.point').count()>0
        with page.expect_download() as event:page.locator('#json-export').click()
        event.value.save_as(a.output/'filtered.jsonl');exported=[json.loads(s) for s in (a.output/'filtered.jsonl').read_text().splitlines()]
        assert len(exported)==39 and all(r['n']==2 and r['H']==6 for r in exported)
        with page.expect_download() as event:page.locator('#save-view').click()
        event.value.save_as(a.output/'observation.json');assert json.loads((a.output/'observation.json').read_text())['status']=='proposed'
        page.locator('#dataset').select_option('power-residues');page.wait_for_function("document.getElementById('row-count').textContent.includes('2,015')")
        page.locator('#chart').select_option('heatmap');page.locator('#x').select_option('n');page.locator('#y').select_option('modulus');page.locator('#z').select_option('residue_count')
        page.screenshot(path=str(a.output/'observatory.png'),full_page=True)
        # Values above 2^53 must survive exact filtering/export.
        page.locator('#dataset').select_option('forward-inverse');page.wait_for_function("document.querySelector('#description').textContent.startsWith('forward-inverse')")
        page.locator('[data-filter=n]').select_option('64');page.locator('#cmin').fill(str(2**53+1));page.wait_for_timeout(100)
        page.locator('#tbody tr').first.click();big=json.loads(page.locator('#detail').inner_text());assert isinstance(big['c'],str) and int(big['c'])>2**53
        page.locator('#cmin').fill('NaN');assert page.locator('#error').inner_text()
        if a.route_local_files:
            page.route('**/power-residues.jsonl.gz',lambda route:route.fulfill(body=gzip.compress(b'{}\n'),content_type='application/gzip'))
            page.locator('#dataset').select_option('power-residues')
            page.wait_for_function("document.getElementById('row-count').textContent === '読込み失敗'")
            assert page.locator('#tbody tr').count()==0
        assert not errors,errors
        browser.close()
    (a.output/'browser-report.json').write_text(json.dumps({'status':'PASS','browser':'Playwright bundled Chromium','checks':['dataset selection','filters','axes','line/log','histogram','heatmap','raw lookup','exact >2^53','data export','observation export','invalid input display','hash mismatch rejection'],'page_errors':errors},indent=2)+'\n')
    print(json.dumps({'status':'PASS','output':str(a.output)}))

if __name__=='__main__':main()
