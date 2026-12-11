"""Real HTTP/Chromium regression of every boundary detail and adversarial inputs.

Fixtures are built independently of the producer and validators. Hashes are
rebound for semantic mutations so checksums alone cannot make the test pass.
The original repository files are never changed by these fixtures.
"""
import argparse,atexit,copy,gzip,hashlib,json,socket,subprocess,sys,tempfile,time
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];DATA=ROOT/'datasets/phase-4'
def sha(b):return hashlib.sha256(b).hexdigest()
def canon(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def mutate_fixture(kind):
    d=json.loads((DATA/'boundary-guarantees-manifest.json').read_text());layer=json.loads((DATA/'boundary-guarantees.json').read_text());blobs={k:(ROOT/e['path']).read_bytes() for k,e in d['inputs'].items()};m=json.loads(blobs['primary_manifest']);original=[json.loads(s) for s in gzip.decompress(blobs['boundary']).splitlines()];final=json.loads(blobs['final']);ref=json.loads(blobs['refinement']);follow=json.loads(gzip.decompress(blobs['followup']))
    f=next(r for r in final['cells'] if (r['n'],r['p'],r['q'],r['c'])==(3,1,2,'3'));cell=next(c for c in layer['cells'] if c['record_id']==f['record_id'])
    if kind=='manifest SHA':m['implementation_sha']='f'*40
    elif kind=='negative witness':f['witness']=[['1'],['-1','-1']]
    elif kind=='term count':f['witness']=[['1'],['0']]
    elif kind=='noninteger':f['witness']=[['1.5'],['0','0']]
    elif kind=='wrong type':f['witness']=[[True],['0','0']]
    elif kind=='another Subject witness':f['witness']=[['7'],['5','6']]
    elif kind=='wrong degree':f['n']=2
    elif kind=='wrong constant':f['c']='4'
    elif kind=='unknown original record':f['record_id']='P4-finite-boundaries-999999'
    elif kind=='parent hash':final['parent_sha256']='f'*64
    elif kind=='final state':f['updated_global_existence']='unknown';f['witness']=None
    elif kind=='unknown proof':f['proof_ids']=['T999']
    elif kind=='known but misapplied proof':f['proof_ids']=['T215']
    elif kind=='duplicate Subject same row count':
        for k in ['n','m','p','q','k','c']:original[1][k]=original[0][k]
    elif kind=='out of scope Subject':original[0]['p']=4;original[0]['k']=4
    elif kind=='illegal history transition':
        c=next(c for c in layer['cells'] if c['stages'][0]['status']=='yes');c['stages'][2]['status']='unknown'
    elif kind=='wrong history parent':cell['stages'][1]['parent_id']='unknown'
    elif kind=='missing middle history':cell['stages'].pop(1)
    elif kind=='missing initial witness':next(c for c in layer['cells'] if c['stages'][0]['status']=='yes')['stages'][0]['witness']=None
    elif kind=='partial layer':layer['cells'].pop()
    elif kind=='partial followup':follow['results'][0]['complete']=False
    elif kind=='incorrect transformation':cell['stages'][2]['transformation']['append_negative']=['2']
    elif kind=='incomplete compressed data':original.pop()
    else:raise ValueError(kind)
    raw=b''.join(canon(r)+b'\n' for r in original);packed=gzip.compress(raw,mtime=0);entry=next(e for e in m['datasets'] if e['id']=='finite-boundaries');entry.update(bytes=len(raw),compressed_bytes=len(packed),sha256=sha(raw))
    # Keep declared row count at 572 for missing/duplicate coverage mutations.
    blobs.update(primary_manifest=canon(m),boundary=packed,refinement=canon(ref),final=canon(final),followup=gzip.compress(canon(follow),mtime=0))
    # Rebind unrelated parent and primary hashes, preserving the defect under test.
    if kind!='parent hash':final['parent_sha256']=sha(blobs['refinement'])
    ref['primary_boundary_sha256']=entry['sha256'];blobs['refinement']=canon(ref)
    if kind!='parent hash':final['parent_sha256']=sha(blobs['refinement'])
    follow['primary_manifest_hash']=sha(blobs['primary_manifest']);blobs['followup']=gzip.compress(canon(follow),mtime=0)
    final['input_hash']=sha(canon({'parent_sha256':final['parent_sha256'],'witness':final['literature_witness'],'sources':final['source_hashes']}));blobs['final']=canon(final)
    for k,b in blobs.items():d['inputs'][k].update(bytes=len(b),sha256=sha(b))
    ih=sha(canon({'specification':d['specification'],'sources':d['source_hashes'],'inputs':d['inputs']}));d['input_hash']=ih;layer['input_hash']=ih;layer['inputs']=copy.deepcopy(d['inputs']);layer_raw=canon(layer);d['layer'].update(bytes=len(layer_raw),sha256=sha(layer_raw))
    bodies={e['path']:blobs[k] for k,e in d['inputs'].items()};bodies[d['layer']['path']]=layer_raw;bodies['datasets/phase-4/boundary-guarantees-manifest.json']=canon(d);return bodies

def run(browser_executable,output):
    output.mkdir(parents=True,exist_ok=True);server=subprocess.Popen([sys.executable,str(ROOT/'analysis/serve.py'),'--port','8765'],cwd=ROOT,stdout=(output/'http.log').open('w'),stderr=subprocess.STDOUT);atexit.register(server.terminate)
    for _ in range(200):
        try:s=socket.create_connection(('127.0.0.1',8765),.1);s.close();break
        except OSError:time.sleep(.02)
    report={'transport':'actual python analysis/serve.py, loopback HTTP','assessment':'implementation-side regression; separate independent differential audit still required','head_sha':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'cells':[],'mutations':[]};errors=[];url='http://127.0.0.1:8765/analysis/boundary.html'
    manifest=json.loads((DATA/'manifest.json').read_text());entry=next(e for e in manifest['datasets'] if e['id']=='finite-boundaries');primary=[json.loads(s) for s in gzip.decompress((DATA/entry['path']).read_bytes()).splitlines()];refined={r['record_id']:r for r in json.loads((DATA/'boundary-refinement.json').read_text())['cells']};final={r['record_id']:r for r in json.loads((DATA/'boundary-final-assessment.json').read_text())['cells']}
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=str(browser_executable),headless=True,args=['--no-sandbox','--disable-dev-shm-usage']);context=browser.new_context(viewport={'width':1440,'height':1080},accept_downloads=True);context.tracing.start(screenshots=True,snapshots=True,sources=True);page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.goto(url);page.wait_for_function('window.boundaryReady===true');assert page.locator('#error').inner_text()==''
        assert '存在 250 / 非存在 320 / 今回未判定 2' in page.locator('#totals').inner_text();snap=page.evaluate('window.boundarySnapshot');assert len(snap['cells'])==572
        expected={r['record_id']:r for r in primary};bykey={(r['n'],r['p'],r['q'],r['c']):r for r in primary};witnesses=0;initial_witnesses=0
        for n in [2,3,4,6]:
            page.locator('#degree').select_option(str(n))
            for c in range(-5,6):
                page.locator('#constant').select_option(str(c))
                for a in range(4):
                    for q in range(4):
                        td=page.locator('#map tr').nth(a+1).locator('td').nth(q)
                        if a+q>4:assert td.inner_text()=='—';continue
                        td.click();data=json.loads(page.locator('#detail').inner_text());r=bykey[n,a,q,str(c)];assert data['record_id']==r['record_id'];assert data['subject']['equation']=={k:r[k] for k in ['n','p','q','c']};assert len(data['stages'])==3
                        states=[r['global_existence'],refined.get(r['record_id'],{}).get('updated_global_existence',r['global_existence']),final.get(r['record_id'],{}).get('updated_global_existence',r['global_existence'])];assert [s['status'] for s in data['stages']]==states
                        assert page.locator('#timeline section').count()==3;assert r['record_id'] in page.locator('#raw').get_attribute('href')
                        for i in [0,2]:
                            step=data['stages'][i]
                            if step['status']=='yes':
                                x,y=[[int(v) for v in side] for side in step['witness']];assert len(x)==a and len(y)==q and all(v>=0 for v in x+y);assert sum(v**n for v in x)-sum(v**n for v in y)==c
                                if i==0:assert all(v<=5 for v in x+y);initial_witnesses+=1
                                else:witnesses+=1
                        report['cells'].append(data)
        assert initial_witnesses==242 and witnesses==250
        # Representatives with actual visible human-readable history and source links.
        representatives=[(2,1,1,'0'),(2,0,0,'1'),(2,0,3,'2'),(3,1,1,'2'),(3,1,2,'2'),(3,2,2,'4'),(3,1,2,'3'),(3,1,3,'-5'),(3,3,1,'5'),(3,1,3,'4')]
        for n,a,q,c in representatives:
            page.locator('#degree').select_option(str(n));page.locator('#constant').select_option(c);page.locator('#map tr').nth(a+1).locator('td').nth(q).click();page.screenshot(path=str(output/f'cell-{n}-{a}-{q}-{c}.png'),full_page=True)
        data=next(c for c in report['cells'] if c['subject']['equation']=={'n':3,'p':1,'q':2,'c':'3'});assert [s['status'] for s in data['stages']]==['unknown','unknown','yes'];assert data['stages'][1]['finite_search'];assert int(data['stages'][2]['witness'][0][0])>5
        kinds=['manifest SHA','negative witness','term count','noninteger','wrong type','another Subject witness','wrong degree','wrong constant','unknown original record','parent hash','final state','unknown proof','known but misapplied proof','duplicate Subject same row count','out of scope Subject','illegal history transition','wrong history parent','missing middle history','missing initial witness','partial layer','partial followup','incorrect transformation','incomplete compressed data']
        for kind in kinds:
            fixtures=mutate_fixture(kind);bad=context.new_page();bad.on('pageerror',lambda e:errors.append(str(e)))
            def handler(route):
                path=urlparse(route.request.url).path.lstrip('/')
                if path in fixtures:route.fulfill(body=fixtures[path],status=200)
                else:route.continue_()
            bad.route('**/*',handler);bad.goto(url);bad.wait_for_function("document.querySelector('#error').textContent.length>0")
            assert bad.evaluate('window.boundaryReady') is False;assert bad.locator('#map td').count()==0;assert bad.locator('#timeline section').count()==0;assert bad.locator('#raw').get_attribute('href') is None
            expected_error={'manifest SHA':'来歴','negative witness':'非負','term count':'項数','wrong history parent':'DAG','missing middle history':'3段階','missing initial witness':'証人','partial layer':'保証セル数','partial followup':'完全性','illegal history transition':'状態不一致'}
            if kind in expected_error:assert expected_error[kind] in bad.locator('#error').inner_text(),(kind,bad.locator('#error').inner_text())
            report['mutations'].append({'kind':kind,'rejected':True,'error':bad.locator('#error').inner_text()})
            if kind in ['manifest SHA','negative witness']:bad.screenshot(path=str(output/('rejected-'+kind.replace(' ','-')+'.png')),full_page=True)
            bad.close()
        # Failure after a valid snapshot must clear the previous guarantee and raw link.
        page.route('**/boundary-guarantees.json',lambda route:route.fulfill(status=503,body='partial'));page.locator('#reload').click();page.wait_for_function("document.querySelector('#error').textContent.length>0");assert page.locator('#map td').count()==0;assert page.locator('#raw').get_attribute('href') is None;assert page.evaluate('window.boundarySnapshot') is None
        page.unroute('**/boundary-guarantees.json');page.locator('#reload').click();page.wait_for_function('window.boundaryReady===true');assert page.locator('#error').inner_text()==''
        context.tracing.stop(path=str(output/'trace.zip'));report.update(status='PASS',browser=browser.version,initial_witnesses=initial_witnesses,final_witnesses=witnesses,page_errors=errors,failed_snapshot_cleared=True,reload_recovered=True);assert not errors;browser.close()
    server.terminate();(output/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k not in ['cells','mutations']}|{'cells':len(report['cells']),'rejected_mutations':len(report['mutations'])}))
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--browser-executable',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();run(a.browser_executable,a.output)
