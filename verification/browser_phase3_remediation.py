#!/usr/bin/env python3
"""Implementation-owner Chromium regression for Phase 3 audit findings.

Starts a loopback HTTP server. If this host isolates browser loopback, serves the
same static bytes through Playwright request routing and records that fallback.
Adversarial fixtures are in memory; committed mathematical data are never edited.
"""
import argparse, asyncio, copy, csv, gzip, hashlib, http.server, io, json
import math, mimetypes, re, subprocess, threading
from collections import Counter
from datetime import datetime, timezone
from functools import partial
from pathlib import Path
from urllib.parse import urlparse
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]
BASE = 'abe4f131089f1a8f63a605ccf05a390d98e4d544'
MANIFEST = json.loads((ROOT/'datasets/phase-3/manifest.json').read_text())
RECORDS = {e['id']: [json.loads(s) for s in gzip.decompress((ROOT/'datasets/phase-3'/e['path']).read_bytes()).splitlines()] for e in MANIFEST['datasets']}
def encoded(value): return json.dumps(value, ensure_ascii=False, separators=(',', ':')).encode()
def fixture(dataset, records=None):
    m = copy.deepcopy(MANIFEST); bodies = {}
    if records is not None:
        raw = b''.join(encoded(r)+b'\n' for r in records); packed = gzip.compress(raw, mtime=0)
        e = next(e for e in m['datasets'] if e['id']==dataset)
        e.update(rows=len(records), bytes=len(raw), compressed_bytes=len(packed), sha256=hashlib.sha256(raw).hexdigest(), fields=list(dict.fromkeys(k for r in records for k in r)))
        m['total_rows'] = sum(e['rows'] for e in m['datasets']); bodies[e['path']] = packed
    return m, bodies
async def select(page, key, value): await page.locator('#'+key).select_option(value)
async def ready(page, dataset):
    await page.wait_for_function("id => document.querySelector('#description').textContent.startsWith(id+' · ') && !document.querySelector('#save-view').disabled", arg=dataset)
    assert await page.locator('#error').inner_text() == ''
async def geometry(page):
    result = await page.locator('#plot').evaluate('''svg => ({
      points:[...svg.querySelectorAll('circle,rect.point')].map(e=>Object.fromEntries([...e.attributes].map(a=>[a.name,a.value]))),
      lines:[...svg.querySelectorAll('polyline')].map(e=>e.getAttribute('points')),
      labels:[...svg.querySelectorAll('text')].map(e=>e.textContent),
      titles:[...svg.querySelectorAll('title')].map(e=>e.textContent)
    })''')
    for p in result['points']:
        for key in ['cx','cy','x','y','width','height','r']:
            if key in p: assert math.isfinite(float(p[key])), p
        assert 'NaN' not in p.get('fill','') and 'Infinity' not in p.get('fill','')
    for line in result['lines']:
        assert all(math.isfinite(float(v)) for v in re.split('[ ,]',line) if v), line
    assert all('NaN' not in t and 'Infinity' not in t for t in result['labels'])
    return result
async def download(page, control, path):
    async with page.expect_download() as info: await page.locator('#'+control).click()
    d=await info.value; await d.save_as(path); return path.read_text()

def numeric(v):
    if v is None or isinstance(v,(bool,dict,list)) or v=='': return None
    try: n=float(v)
    except (ValueError,TypeError): return None
    return n if math.isfinite(n) else None

def reference(rows, chart, x, y, z, series, log):
    if chart=='histogram':
        counts=Counter((str(r[x]), str(r.get(series,'')) if series else '全系列') for r in rows if r.get(x) is not None and r[x]!='')
        return sum(numeric(a) is not None for a,_ in counts), counts
    def valid(r):
        xx,yy=numeric(r.get(x)),numeric(r.get(y))
        return xx is not None and yy is not None and (not log or yy>0) and (chart!='heatmap' or numeric(r.get(z)) is not None)
    return sum(valid(r) for r in rows), None

async def main(a):
    a.output.mkdir(parents=True,exist_ok=True)
    report={'assessment':'implementation-owner self-verification; not an independent audit','executed_at_utc':datetime.now(timezone.utc).isoformat(),'datasets':[], 'rejections':[], 'synthetic_geometry':[], 'page_errors':[]}
    class Handler(http.server.SimpleHTTPRequestHandler):
        def log_message(self,*args): pass
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(ROOT)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{server.server_port}/analysis/'
    async with async_playwright() as p:
        browser=await p.chromium.launch(executable_path=a.browser_executable,headless=True,args=['--no-sandbox','--no-zygote','--single-process','--disable-dev-shm-usage'])
        report['browser']=browser.version; report['browser_executable_sha256']=hashlib.sha256(Path(a.browser_executable).read_bytes()).hexdigest()
        context=await browser.new_context(viewport={'width':1440,'height':1100})
        trial=await context.new_page()
        try:
            await trial.goto(url,timeout=5000); await trial.wait_for_function('window.observatoryReady === true',timeout=5000)
            await ready(trial,'constant-fibers'); report['transport']='loopback HTTP'
        except Exception as exc: report['transport']='same-static-bytes request routing';report['loopback_attempt']=str(exc).splitlines()[0]
        # Keep the context alive for single-process Chromium on restricted hosts.
        async def page_for(m=None,bodies=None,baseline=False,delays=None):
            page=await context.new_page()
            page.on('pageerror',lambda e:report['page_errors'].append(str(e)))
            async def route(req):
                path=urlparse(req.request.url).path
                if delays and Path(path).name in delays:
                    started, release=delays[Path(path).name];started.set();await release.wait()
                if path.endswith('/manifest.json') and m is not None: body=encoded(m)
                elif bodies and Path(path).name in bodies: body=bodies[Path(path).name]
                elif baseline and path in ['/analysis/app.js','/analysis/index.html','/analysis/']:
                    file='analysis/app.js' if path.endswith('app.js') else 'analysis/index.html'
                    body=subprocess.check_output(['git','show',BASE+':'+file],cwd=ROOT)
                else:
                    file=(ROOT/path.lstrip('/')).resolve()
                    if file.is_dir(): file=file/'index.html'
                    if not file.is_relative_to(ROOT) or not file.exists(): await req.fulfill(status=404,body='missing');return
                    body=file.read_bytes()
                await req.fulfill(body=body,content_type=mimetypes.guess_type(path)[0] or ('text/html' if path.endswith('/') else 'application/octet-stream'))
            # Fixtures and transport fallback share a byte-for-byte static route.
            if report['transport']!='loopback HTTP' or m is not None or bodies or baseline or delays:
                await page.route('http://127.0.0.1:'+str(server.server_port)+'/**',route)
            await page.goto(url);return page
        async def audit_sample(page):
            await ready(page,'constant-fibers')
            for k,v in [('n','2'),('p','1'),('q','1'),('H','6')]: await page.locator('[data-filter='+k+']').select_option(v)
            assert (await page.locator('#row-count').inner_text()).startswith('39 /')
        # Reproduce the old target from git blobs, not from a previous report.
        before=await page_for(baseline=True);await audit_sample(before)
        await select(before,'x','count');await select(before,'y','count');await select(before,'series','');await select(before,'scale','log');await select(before,'chart','histogram')
        old_good=await before.locator('#plot rect.point').count();await select(before,'y','c');old_bad=await before.locator('#plot rect.point').count()
        assert (old_good,old_bad)==(3,2)
        report['before_M01']={'bars_before_unused_y_change':old_good,'bars_after_unused_y_change':old_bad,'notice':await before.locator('#plot-notice').inner_text(),'reference_after_wrong_c_positive_filter':{'1':17,'2':2}}
        await before.screenshot(path=a.output/'before-M01.png',full_page=True)
        await select(before,'dataset','forward-inverse');await ready(before,'forward-inverse')
        await before.locator('[data-filter=n]').select_option('64');await before.locator('[data-filter=task]').select_option('single_power_preimage')
        await select(before,'chart','scatter');await select(before,'scale','linear');await select(before,'x','c');await select(before,'y','inverse_seconds')
        report['before_M02']=await before.locator('#plot circle').evaluate_all('es=>es.map(e=>({cx:e.getAttribute("cx"),cy:e.getAttribute("cy")}))')
        assert report['before_M02'][0]['cx']=='NaN';await before.screenshot(path=a.output/'before-M02.png',full_page=True);await before.close()
        bad=copy.deepcopy(MANIFEST);bad['implementation_sha']='f'*40;bad['input_hash']='a'*64
        before=await page_for(m=bad,baseline=True);await audit_sample(before)
        saved=json.loads(await download(before,'save-view',a.output/'before-M03-observation.json'))
        detail=json.loads(await before.locator('#detail').inner_text())
        assert saved['implementation_sha']!=detail['implementation_sha']
        report['before_M03']={'export_sha':saved['implementation_sha'],'row_sha':detail['implementation_sha'],'export_input_hash':saved['manifest_input_hash'],'row_input_hash':detail['input_hash']}
        await before.screenshot(path=a.output/'before-M03.png',full_page=True);await before.close()
        # Full normal data: independent population/aggregation and geometry checks.
        page=await page_for();await ready(page,'constant-fibers')
        for e in MANIFEST['datasets']:
            await page.locator('#reset').click();await select(page,'dataset',e['id']);await ready(page,e['id'])
            await select(page,'chart','scatter');await select(page,'scale','linear')
            await select(page,'series','algorithm' if 'algorithm' in e['fields'] else '')
            config=await page.evaluate('Object.fromEntries(["x","y","z","series"].map(k=>[k,document.getElementById(k).value]))')
            checks=[]
            for chart in ['scatter','line','heatmap','histogram']:
                await select(page,'chart',chart)
                for scale in ['linear','log']:
                    await select(page,'scale',scale);g=await geometry(page)
                    count,counts=reference(RECORDS[e['id']],chart,**config,log=scale=='log')
                    assert len(g['points'])==min(2500,count),(e['id'],chart,scale,len(g['points']),count)
                    if counts:
                        for point in g['points']: assert int(point['data-frequency'])==counts[(point['data-exact-x'],point['data-series'])]
                    checks.append({'chart':chart,'scale':scale,'valid_points':count,'drawn_points':len(g['points'])})
            await page.locator('#tbody tr').first.click();d=json.loads(await page.locator('#detail').inner_text());assert d in RECORDS[e['id']]
            assert d['record_id'] in await page.locator('#raw-link').inner_text()
            raw=await download(page,'json-export',a.output/'temporary.jsonl');exported=[json.loads(s) for s in raw.splitlines()];assert {r['record_id'] for r in exported}=={r['record_id'] for r in RECORDS[e['id']]}
            assert {r['record_id']:r for r in exported}=={r['record_id']:r for r in RECORDS[e['id']]}
            csv_text=await download(page,'export',a.output/'temporary.csv');csv_rows=list(csv.DictReader(io.StringIO(csv_text)));assert len(csv_rows)==e['rows']
            for actual,expected in zip(csv_rows,exported):
                for k in e['fields']:
                    value=expected.get(k);expect='' if value is None else json.dumps(value,ensure_ascii=False,separators=(',',':')) if isinstance(value,(dict,list,bool)) else str(value)
                    # JSON numeric formatting can differ across Python and JavaScript.
                    assert actual[k]==expect or isinstance(value,float) and float(actual[k])==value or isinstance(value,(dict,list,bool)) and json.loads(actual[k])==value,(e['id'],k)
            observation=json.loads(await download(page,'save-view',a.output/'temporary-observation.json'))
            assert observation['provenance']['dataset']==e['id'] and observation['provenance']['dataset_sha256']==e['sha256']
            assert observation['view']['provenance']==observation['provenance']
            report['datasets'].append({'id':e['id'],'rows':e['rows'],'checks':checks,'json_export_sha256':hashlib.sha256(raw.encode()).hexdigest(),'csv_export_sha256':hashlib.sha256(csv_text.encode()).hexdigest()})
        await page.close()
        page=await page_for();await audit_sample(page)
        await select(page,'x','count');await select(page,'series','')
        hist=[]
        for y in ['count','c','minimum_height']:
            await select(page,'chart','scatter');await select(page,'y',y);await select(page,'chart','histogram')
            assert not await page.locator('#y').is_enabled()
            for scale in ['linear','log']:
                await select(page,'scale',scale);g=await geometry(page)
                freq={p['data-exact-x']:int(p['data-frequency']) for p in g['points']};assert freq=={'1':34,'2':4,'7':1};hist.append({'unused_y':y,'scale':scale,'frequency':freq})
        await select(page,'scale','linear');g=await geometry(page)
        for bar in g['points']: assert math.isclose(float(bar['height']),280*int(bar['data-frequency'])/34)
        await select(page,'scale','log')
        report['M01']=hist;await page.screenshot(path=a.output/'after-M01.png',full_page=True)
        await select(page,'dataset','forward-inverse');await ready(page,'forward-inverse');await select(page,'chart','scatter');await select(page,'scale','linear')
        await page.locator('[data-filter=n]').select_option('64');await page.locator('[data-filter=task]').select_option('single_power_preimage')
        await select(page,'x','c');await select(page,'y','inverse_seconds');g=await geometry(page);assert len(g['points'])==1
        assert float(g['points'][0]['cx'])==505 and float(g['points'][0]['cy'])==190
        await page.locator('#plot circle').click();big=json.loads(await page.locator('#detail').inner_text());assert big['c']==str(7**64)
        report['M02']={'record_id':big['record_id'],'c':big['c'],'geometry':g}
        exact=json.loads((await download(page,'json-export',a.output/'huge-exact.jsonl')).strip());assert exact==big
        await download(page,'export',a.output/'huge-exact.csv');await download(page,'save-view',a.output/'verified-observation.json')
        await page.screenshot(path=a.output/'after-M02.png',full_page=True)
        await page.reload();await ready(page,'forward-inverse');assert (await page.locator('#row-count').inner_text()).startswith('1 /');await geometry(page)
        await page.close()
        # Synthetic values are UI fixtures, not new mathematical research data.
        base=RECORDS['constant-fibers'][0]
        cases={'positive_constant':[(str(7**64),str(7**64))], 'negative_constant':[(-7**64,-7**64)], 'zero':[(0,0)],'identical':[(9,9)]*3,
               'rounded_integers':[('9007199254740993','5'),('9007199254740992','5')],
               'opposite_huge':[('-'+'1'+'0'*308,'-'+'1'+'0'*308),('0','0'),('1'+'0'*308,'1'+'0'*308)],
               'omissions':[(None,None),('bad','bad'),('9'*400,'9'*400),('1','1'),('-1','-1'),('0','0')]}
        for name,values in cases.items():
            rs=[dict(base,record_id=f'constant-fibers-{i:06}',raw_data_id=f'constant-fibers-{i:06}',c=None if x is None else str(x),count=None if y is None else str(y)) for i,(x,y) in enumerate(values)]
            m,b=fixture('constant-fibers',rs);page=await page_for(m,b);await ready(page,'constant-fibers');await select(page,'series','');await select(page,'x','c');await select(page,'chart','scatter');await select(page,'y','count');await select(page,'chart','heatmap');await select(page,'z','count')
            for chart in ['scatter','line','heatmap','histogram']:
                await select(page,'chart',chart)
                for scale in ['linear','log']:
                    await select(page,'scale',scale);g=await geometry(page);count,_=reference(rs,chart,'c','count','count','',scale=='log');assert len(g['points'])==count
            if name=='rounded_integers':
                await select(page,'sort','c');await page.locator('#tbody tr').first.click();assert json.loads(await page.locator('#detail').inner_text())['c']=='9007199254740992'
                await page.locator('#cmin').fill('9007199254740993');assert (await page.locator('#row-count').inner_text()).startswith('1 /')
                out=json.loads((await download(page,'json-export',a.output/'rounded-exact.jsonl')).strip());assert out['c']=='9007199254740993'
            report['synthetic_geometry'].append({'case':name,'graph_scale_checks':8});await page.close()
        large=[dict(base,record_id=f'constant-fibers-{i:06}',raw_data_id=f'constant-fibers-{i:06}',count=str(i%3000),c=[None,'0','-1','bad'][i%4]) for i in range(7000)]
        m,b=fixture('constant-fibers',large);page=await page_for(m,b);await ready(page,'constant-fibers');await select(page,'series','');await select(page,'x','count');await select(page,'chart','histogram');await select(page,'scale','log')
        g=await geometry(page);assert len(g['points'])==2500;expected=Counter(r['count'] for r in large)
        for v in g['points']:assert int(v['data-frequency'])==expected[v['data-exact-x']]
        report['large_histogram']={'input_rows':7000,'groups':3000,'drawn_points':2500,'frequency_sum':sum(expected.values()),'notice':await page.locator('#plot-notice').inner_text()}
        await page.screenshot(path=a.output/'all-row-frequency-cap.png',full_page=True);await page.close()
        # Rejections with coherent byte/hash/count metadata, except the intentionally broken contract.
        bads=[]
        for key,value in [('implementation_sha','f'*40),('input_hash','a'*64),('schema_version','4')]:
            m,b=fixture('constant-fibers');m[key]=value;bads.append((key,m,b))
        for name,change in [('spec_version',lambda m,e:m['specification'].update(version='4')),('mixed_entry',lambda m,e:e.update(path='finite-solvability.jsonl.gz')),('fields_missing',lambda m,e:e['fields'].remove('input_hash')),('fields_union',lambda m,e:e['fields'].append('absent')),('row_count',lambda m,e:(e.update(rows=e['rows']+1),m.update(total_rows=m['total_rows']+1))),('hash',lambda m,e:e.update(sha256='0'*64)),('entry_id',lambda m,e:e.update(id='other')),('entry_provenance',lambda m,e:e.update(implementation_sha='f'*40)),('input_binding',lambda m,e:m['specification']['degrees'].append(65)),('inheritance_contract',lambda m,e:m.update(record_resolution='arbitrary inheritance'))]:
            m,b=fixture('constant-fibers');e=next(e for e in m['datasets'] if e['id']=='constant-fibers');change(m,e);bads.append((name,m,b))
        for key in ['implementation_sha','input_hash']:
            for kind in ['missing','type','different']:
                rs=copy.deepcopy(RECORDS['constant-fibers']);rs[0].pop(key) if kind=='missing' else rs[0].update({key:7 if kind=='type' else 'f'*(40 if key=='implementation_sha' else 64)})
                m,b=fixture('constant-fibers',rs);bads.append(('row_'+key+'_'+kind,m,b))
        for name,change in [('mixed_row',lambda r:r.update(experiment_id='finite-solvability')),('duplicate_id',lambda r:r.update(record_id='constant-fibers-000001')),('non_object',None)]:
            rs=copy.deepcopy(RECORDS['constant-fibers']);change(rs[0]) if change else rs.__setitem__(0,[])
            if name=='non_object':
                m,b=fixture('constant-fibers');raw=b'[]\n';packed=gzip.compress(raw);e=next(e for e in m['datasets'] if e['id']=='constant-fibers');e.update(bytes=len(raw),compressed_bytes=len(packed),sha256=hashlib.sha256(raw).hexdigest(),rows=1);m['total_rows']=sum(e['rows'] for e in m['datasets']);b[e['path']]=packed
            else:m,b=fixture('constant-fibers',rs)
            bads.append((name,m,b))
        for name,raw in [('invalid_JSONL',b'{no json}\n'),('broken_gzip',b'not a gzip stream')]:
            m,b=fixture('constant-fibers');e=next(e for e in m['datasets'] if e['id']=='constant-fibers');packed=raw if name=='broken_gzip' else gzip.compress(raw);b[e['path']]=packed;e.update(compressed_bytes=len(packed),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest());bads.append((name,m,b))
        for name,m,b in bads:
            page=await page_for(m,b);await page.wait_for_function("document.querySelector('#row-count').textContent==='読込み失敗'")
            assert await page.locator('#error').inner_text();assert await page.locator('#tbody tr').count()==0;assert await page.locator('#plot circle,#plot rect.point').count()==0
            assert not await page.locator('#save-view').is_enabled() and not await page.locator('#export').is_enabled() and not await page.locator('#json-export').is_enabled()
            assert await page.locator('#revision').inner_text()=='—'
            report['rejections'].append({'fixture':name,'error':await page.locator('#error').inner_text()})
            if name=='implementation_sha':await page.screenshot(path=a.output/'after-M03-rejected.png',full_page=True)
            await page.close()
        # Rapid selection, delayed old success/failure, edits during the pending load.
        for failure in [False,True]:
            started,release=asyncio.Event(),asyncio.Event();delays={'power-residues.jsonl.gz':(started,release)}
            body={'power-residues.jsonl.gz':b'invalid gzip'} if failure else None
            page=await page_for(bodies=body,delays=delays);await ready(page,'constant-fibers');await select(page,'dataset','power-residues');await started.wait()
            assert not await page.locator('#save-view').is_enabled();assert await page.locator('#tbody tr').count()==0;assert await page.locator('#revision').inner_text()=='—'
            await page.locator('#query').fill('single_power_preimage');await select(page,'dataset','forward-inverse');await ready(page,'forward-inverse')
            assert await page.locator('#query').input_value()=='single_power_preimage';assert (await page.locator('#row-count').inner_text()).startswith('58 /')
            release.set();await page.wait_for_timeout(150);await ready(page,'forward-inverse')
            obs=json.loads(await download(page,'save-view',a.output/('race-failure.json' if failure else 'race-success.json')));assert obs['provenance']['dataset']=='forward-inverse'
            assert all(r.startswith('forward-inverse-') for r in obs['record_ids']);await page.close()
        report['races']=['late old success ignored','late old failure ignored','pending load has no exportable snapshot','query edited during loading retained','saved provenance matches committed dataset']
        assert not report['page_errors'], report['page_errors']
        await browser.close()
    server.shutdown()
    for name in ['temporary.jsonl','temporary.csv','temporary-observation.json']:(a.output/name).unlink(missing_ok=True)
    report['status']='PASS';report['target_head']=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    report['static_inputs_sha256']={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in list((ROOT/'analysis').glob('*'))+[ROOT/'verification/browser_phase3_remediation.py'] if p.is_file()}
    (a.output/'browser-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'status':'PASS','transport':report['transport'],'datasets':len(report['datasets']),'rejected_fixtures':len(report['rejections']),'output':str(a.output)}))

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--browser-executable',required=True);ap.add_argument('--output',type=Path,required=True)
    asyncio.run(main(ap.parse_args()))
