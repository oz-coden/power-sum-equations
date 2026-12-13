#!/usr/bin/env python3
"""Implementation-owner browser verification with separate Python/Decimal expectations.

Does not import viewer aggregation or comparison functions for expected results.
All fixtures are served by a separate loopback HTTP handler; no request routing.
"""
import argparse, asyncio, copy, csv, gzip, hashlib, http.server, io, json, math, re, threading, traceback, subprocess
from collections import Counter, defaultdict
from datetime import datetime, timezone
from decimal import Decimal, localcontext
from functools import partial
from pathlib import Path
from urllib.parse import quote, urlparse
from playwright.async_api import async_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=None
LINE_ISSUES=[]
M=json.loads((ROOT/'datasets/phase-3/manifest.json').read_text())
RECORDS={e['id']:[json.loads(s) for s in gzip.decompress((ROOT/'datasets/phase-3'/e['path']).read_bytes()).splitlines()] for e in M['datasets']}
INT=re.compile(r'^(?:0|-?[1-9][0-9]*)$')
def dump(v):return json.dumps(v,ensure_ascii=False,separators=(',',':'))
def s(v):return '' if v is None else dump(v) if isinstance(v,(dict,list,bool)) else str(v)
def num(v):
 if isinstance(v,(dict,list,bool)) or v is None or not str(v).strip():return None
 try:n=float(v)
 except (ValueError,OverflowError,TypeError):return None
 return n if math.isfinite(n) and (n != 0 or Decimal(str(v)) == 0) else None
def entry(m,id):return next(e for e in m['datasets'] if e['id']==id)
def fixture(id='constant-fibers',rows=None,raw=None):
 m=copy.deepcopy(M);b={}
 if rows is not None or raw is not None:
  e=entry(m,id)
  if raw is None:raw=(''.join(dump(r)+'\n' for r in rows)).encode()
  packed=gzip.compress(raw,mtime=0)
  e.update(rows=len(rows) if rows is not None else 1,bytes=len(raw),compressed_bytes=len(packed),sha256=hashlib.sha256(raw).hexdigest())
  if rows is not None and all(isinstance(r,dict) for r in rows):e['fields']=list(dict.fromkeys(k for r in rows for k in r))
  m['total_rows']=sum(e['rows'] for e in m['datasets']);b[e['path']]=packed
 return m,b
def synthetic(values):
 rows=[]
 for i,(x,y,z) in enumerate(values):
  r=dict(RECORDS['constant-fibers'][0],record_id=f'constant-fibers-{i:06}',raw_data_id=f'constant-fibers-{i:06}',c=x,count=y,minimum_height=z)
  rows.append(r)
 return rows
def ref(rows,chart,x,y,z,series,log):
 groups={};missing=0;reasons=Counter()
 if chart=='histogram':
  for r in rows:
   if r.get(x) is None or r[x]=='':missing+=1;continue
   exact=str(int(s(r[x]))) if INT.fullmatch(s(r[x])) and not isinstance(r[x],bool) else s(r[x])
   k=(exact,s(r.get(series)) if series else '全系列')
   if k not in groups:groups[k]={'r':r,'frequency':0,'exact':exact,'series':k[1]}
   groups[k]['frequency']+=1
  src=list(groups.values())
 else:src=[{'r':r,'series':s(r.get(series)) if series else '全系列'} for r in rows]
 valid=[]
 for d in src:
  r=d['r'];xx=num(r.get(x)); yy=num(d['frequency'] if chart=='histogram' else r.get(y));zz=num(r.get(z))
  if xx is None:reasons['X']+=1
  elif yy is None:reasons['Y']+=1
  elif log and yy<=0:reasons['log']+=1
  elif chart=='heatmap' and zz is None:reasons['color']+=1
  else:valid.append(dict(d,x=xx,y=yy,z=zz))
 return {'groups':groups,'missing':missing,'valid':valid,'reasons':reasons}
def unit(v,lo,hi):
 if lo==hi:return .5
 with localcontext() as c:
  c.prec=100
  return float((Decimal.from_float(v)-Decimal.from_float(lo))/(Decimal.from_float(hi)-Decimal.from_float(lo)))
async def sel(page,key,val):await page.locator('#'+key).select_option(val)
async def ready(page,id):
 await page.wait_for_function("id=>document.getElementById('description').textContent.startsWith(id+' · ') && !document.getElementById('save-view').disabled",arg=id,timeout=15000)
 assert await page.locator('#error').inner_text()==''
async def geometry(page):
 return await page.locator('#plot').evaluate('''svg=>({points:[...svg.querySelectorAll('circle,rect.point')].map(e=>Object.fromEntries([...e.attributes].map(a=>[a.name,a.value]))),lines:[...svg.querySelectorAll('polyline')].map(e=>e.getAttribute('points')),labels:[...svg.querySelectorAll('text')].map(e=>e.textContent),notice:document.getElementById('plot-notice').textContent,legend:document.getElementById('legend').textContent})''')
async def inspect(page,rows,chart,x,y,z,series='',log=False,strict=True):
 expect=ref(rows,chart,x,y,z,series,log);ds=expect['valid'][:2500];g=await geometry(page)
 assert len(g['points'])==len(ds),(chart,x,y,log,len(g['points']),len(ds))
 assert all('NaN' not in v and 'Infinity' not in v for v in g['labels'])
 expected_ids=[d['r']['record_id'] for d in ds]
 assert [p['data-record-id'] for p in g['points']]==expected_ids
 if ds:
  xs=[d['x'] for d in ds];ys=[math.log10(d['y']) if log else d['y'] for d in ds]
  ymin=0.0 if chart=='histogram' and not log else min(ys);ymax=max(ys)
  for d,p,yval in zip(ds,g['points'],ys):
   px=float(p['x'])+(5 if chart=='heatmap' else 4) if 'x' in p else float(p['cx'])
   py=float(p['y'])+(5 if chart=='heatmap' else 0) if 'y' in p else float(p['cy'])
   for k in ['cx','cy','x','y','height','width','r']:
    if k in p:assert math.isfinite(float(p[k]))
   assert math.isfinite(px) and math.isfinite(py)
   if strict:
    ex=70+870*unit(d['x'],min(xs),max(xs));ey=330-280*unit(yval,ymin,ymax)
    assert abs(px-ex)<1e-7 and abs(py-ey)<1e-7,(p,ex,ey)
   assert 'NaN' not in p['fill'] and 'Infinity' not in p['fill']
   if chart=='histogram':
    assert int(p['data-frequency'])==d['frequency'] and p['data-exact-x']==d['exact']
    if not log:assert abs(float(p['height'])-280*d['frequency']/ymax)<1e-7
   if chart=='heatmap':
    zs=[t['z'] for t in ds];light=88-58*unit(d['z'],min(zs),max(zs))
    if strict:assert abs(float(re.search(r',\s*([^,%]+)%\)',p['fill']).group(1))-light)<1e-7
  if chart=='line':
   linegroups=defaultdict(list)
   for d in ds:linegroups[d['series']].append(d)
   assert len(g['lines'])==len(linegroups)
   for label,line in zip(sorted(linegroups),g['lines']):
    parts=[float(v) for v in re.split('[ ,]',line) if v];assert all(math.isfinite(v) for v in parts)
    def key(d):
     v=s(d['r'].get(x));return int(v) if INT.fullmatch(v) else num(v)
    ordered=sorted(linegroups[label],key=key)
    if strict:
     expected=[]
     for d in ordered:expected.extend([70+870*unit(d['x'],min(xs),max(xs)),330-280*unit(math.log10(d['y']) if log else d['y'],ymin,ymax)])
     if not (len(parts)==len(expected) and all(abs(a-b)<1e-7 for a,b in zip(parts,expected))):
      LINE_ISSUES.append({'chart':chart,'x':x,'y':y,'log':log,'actual_polyline':parts,'expected_numeric_x_order':expected,'records':[(d['r']['record_id'],d['r'].get(x)) for d in ds]})
 # These are visible population accounting, independent of point attributes.
 assert f'描画 {len(ds)}点 / 有効 {len(expect["valid"])}点' in g['notice']
 assert f'上限による省略 {max(0,len(expect["valid"])-2500)}点' in g['notice']
 if chart=='histogram':
  assert f'集計対象 {len(rows)-expect["missing"]}行 / 抽出 {len(rows)}行' in g['notice']
  assert f'厳密群 {len(expect["groups"])}。' in g['notice']
 return g
async def download(page,key,path):
 async with page.expect_download() as pending:await page.locator('#'+key).click()
 d=await pending.value;await d.save_as(path);return path.read_text()
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
 def end_headers(self):
  self.send_header('Cache-Control','no-store');super().end_headers()
 def do_GET(self):
  name=Path(urlparse(self.path).path).name
  self.server.requests.append(self.path)
  captured=self.server.bodies.get(name)
  if name in self.server.delays:
   entered,release=self.server.delays[name];entered.set();release.wait(20)
  if name=='manifest.json':captured=dump(self.server.manifest).encode()
  if captured is not None:
   self.send_response(200);self.send_header('Content-Length',str(len(captured)));self.send_header('Content-Type','application/json' if name=='manifest.json' else 'application/octet-stream');self.end_headers()
   try:self.wfile.write(captured)
   except BrokenPipeError:pass
  else:super().do_GET()
async def run(args):
 global OUT
 OUT=args.output
 OUT.mkdir(parents=True,exist_ok=True)
 report={'target_head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'assessment':'implementation-owner verification; independent review required','started_utc':datetime.now(timezone.utc).isoformat(),'transport':'real loopback HTTP for normal, adversarial and delayed responses; no request routing','numeric_axes':[],'view_mutations':[],'normal':[],'M01':[],'boundaries':[],'mutations':[],'races':[],'issues':[],'page_errors':[]}
 server=http.server.ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(ROOT)))
 server.manifest=copy.deepcopy(M);server.bodies={};server.delays={};server.requests=[]
 threading.Thread(target=server.serve_forever,daemon=True).start()
 url=f'http://127.0.0.1:{server.server_port}/analysis/'
 async with async_playwright() as pw:
  browser=await pw.chromium.launch(executable_path=args.browser,headless=True,args=['--no-sandbox','--no-zygote','--single-process','--disable-dev-shm-usage'])
  report['browser']=browser.version;report['browser_sha256']=hashlib.sha256(Path(args.browser).read_bytes()).hexdigest()
  context=await browser.new_context(viewport={'width':1440,'height':1100},accept_downloads=True)
  await context.tracing.start(screenshots=True,snapshots=True,sources=False)
  async def open_page(m=None,b=None,dataset=None,hashstate=None,baseline=False):
   server.manifest=copy.deepcopy(m or M);server.bodies=dict(b or {});server.delays={}
   if baseline:
    for name in ['app.js','contracts.js']:server.bodies[name]=subprocess.check_output(['git','show','90b65e53f229725921e8f3c709c36cad0e6c7533:analysis/'+name],cwd=ROOT)
   page=await context.new_page();page.set_default_timeout(10000)
   page.on('pageerror',lambda e:report['page_errors'].append(str(e)))
   st=hashstate or ({'version':'3','dataset':dataset} if dataset else None)
   await page.goto(url+('#'+quote(dump(st)) if st else ''))
   return page
  try:
   report['before_numeric_axes']=[]
   for id,x,y,backwards_expected in [('algorithm-performance','total_seconds','search_seconds',21),('forward-cost','forward_seconds','output_bits',29),('forward-inverse','inverse_seconds','forward_seconds',4)]:
    before=await open_page(baseline=True);await ready(before,'constant-fibers');await sel(before,'dataset',id);await ready(before,id)
    await sel(before,'chart','line');await sel(before,'scale','linear');await sel(before,'series','');await sel(before,'x',x);await sel(before,'y',y)
    g=await geometry(before);assert len(g['lines'])==1
    xs=[float(v) for v in re.split('[ ,]',g['lines'][0]) if v][::2]
    backwards=sum(b<a-1e-7 for a,b in zip(xs,xs[1:]));assert backwards==backwards_expected
    report['before_numeric_axes'].append({'dataset':id,'x':x,'y':y,'backwards_segments':backwards,'geometry':g})
    await before.screenshot(path=OUT/(id+'-before-numeric-line.png'),full_page=True);await before.close()
   page=await open_page();await ready(page,'constant-fibers')
   for e in M['datasets']:
    await page.locator('#reset').click();await sel(page,'dataset',e['id']);await ready(page,e['id']);await sel(page,'sort','record_id')
    source=sorted(RECORDS[e['id']],key=lambda r:r['record_id'])
    await sel(page,'series','algorithm' if 'algorithm' in e['fields'] else '')
    cfg=await page.evaluate('Object.fromEntries(["x","y","z","series"].map(k=>[k,document.getElementById(k).value]))')
    checks=[]
    for chart in ['scatter','line','heatmap','histogram']:
     await sel(page,'chart',chart)
     for scale in ['linear','log']:
      await sel(page,'scale',scale);g=await inspect(page,source,chart,**cfg,log=scale=='log')
      checks.append({'chart':chart,'scale':scale,'points':len(g['points']),'notice':g['notice']})
    # Table, paging, exact exports, detail, provenance and URL state.
    assert await page.locator('#tbody tr').count()==min(30,len(source))
    if len(source)>30:
     await page.locator('#next').click();await page.locator('#tbody tr').first.click()
     assert json.loads(await page.locator('#detail').inner_text())==source[30]
     await page.locator('#prev').click()
    await page.locator('#tbody tr').first.click();detail=json.loads(await page.locator('#detail').inner_text());assert detail==source[0]
    assert e['path'] in await page.locator('#raw-link').get_attribute('href')
    outjson=await download(page,'json-export',OUT/(e['id']+'.jsonl'))
    assert [json.loads(t) for t in outjson.splitlines()]==source
    outcsv=list(csv.DictReader(io.StringIO(await download(page,'export',OUT/(e['id']+'.csv')))))
    for a,b in zip(source,outcsv):
     for k in e['fields']:
      v=a.get(k)
      assert b[k]==s(v) or isinstance(v,(dict,list)) and json.loads(b[k])==v or isinstance(v,(int,float)) and float(b[k])==v,(e['id'],k)
    assert len(outcsv)==len(source)
    await page.locator('#hypothesis').fill('独立監査：'+e['id'])
    obs=json.loads(await download(page,'save-view',OUT/(e['id']+'-observation.json')))
    assert obs['provenance']['dataset_sha256']==e['sha256'] and obs['implementation_sha']==M['implementation_sha'] and obs['manifest_input_hash']==M['input_hash']
    assert obs['record_ids']==[r['record_id'] for r in source] and obs['selected_record_id']==source[0]['record_id']
    q=source[0]['record_id'];await page.locator('#query').fill(q)
    assert await page.locator('#tbody tr').count()==1
    await page.reload();await ready(page,e['id']);assert await page.locator('#tbody tr').count()==1
    assert json.loads(await page.locator('#detail').inner_text())==source[0]
    await page.locator('#query').fill('');await sel(page,'sort','record_id');await page.locator('#direction').click()
    await page.locator('#tbody tr').first.click();assert json.loads(await page.locator('#detail').inner_text())==source[-1]
    await page.locator('#direction').click()
    fixed=page.locator('[data-filter]').first
    fk=await fixed.get_attribute('data-filter');fv=await fixed.locator('option').nth(1).get_attribute('value')
    await fixed.select_option(fv);subset=[r for r in source if s(r.get(fk))==fv]
    await inspect(page,subset,'histogram',**cfg,log=True)
    fixed_ids=[json.loads(t)['record_id'] for t in (await download(page,'json-export',OUT/(e['id']+'-fixed.jsonl'))).splitlines() if t.strip()]
    assert fixed_ids==[r['record_id'] for r in subset]
    await fixed.select_option('')
    report['normal'].append({'id':e['id'],'rows':len(source),'checks':checks,'exports':'all rows/all fields matched','paging_sort_detail_restore':'PASS','fixed_filter':{'field':fk,'value':fv,'rows':len(subset)}})
   # Noninteger real-data X axes, all-series and split-series paths.
   for id,x,y in [('algorithm-performance','total_seconds','search_seconds'),('forward-cost','forward_seconds','output_bits'),('forward-inverse','inverse_seconds','forward_seconds')]:
    await page.locator('#reset').click();await sel(page,'dataset',id);await ready(page,id)
    source=sorted(RECORDS[id],key=lambda r:r['record_id'])
    split='algorithm' if 'algorithm' in source[0] else 'n'
    for series in ['',split]:
     await sel(page,'chart','scatter');await sel(page,'x',x);await sel(page,'y',y);await sel(page,'series',series);await sel(page,'chart','heatmap');await sel(page,'z',y)
     checks=[]
     for chart in ['scatter','line','heatmap','histogram']:
      await sel(page,'chart',chart)
      for scale in ['linear','log']:
       await sel(page,'scale',scale)
       # Built-in String supplies Number's documented decimal spelling, independently of the target comparator/grouping.
       expected=source
       if chart=='histogram':
        spellings=await page.evaluate('xs=>xs.map(String)',[r.get(x) for r in source])
        expected=[dict(r,**{x:spelling}) if r.get(x) is not None else r for r,spelling in zip(source,spellings)]
       g=await inspect(page,expected,chart,x,y,y,series,scale=='log')
       backwards=0
       for line in g['lines']:
        xs=[float(v) for v in re.split('[ ,]',line) if v][::2]
        backwards+=sum(b<a-1e-7 for a,b in zip(xs,xs[1:]))
       assert backwards==0
       checks.append({'chart':chart,'scale':scale,'points':len(g['points']),'backwards_segments':backwards})
     # Table uses the same numeric contract, checked through exact record lookup.
     await sel(page,'sort',x);await page.locator('#tbody tr').first.click();actual=json.loads(await page.locator('#detail').inner_text())
     expected_first=min((r for r in source if num(r.get(x)) is not None),key=lambda r:Decimal(str(r[x])))
     assert actual['record_id']==expected_first['record_id']
     await sel(page,'sort','record_id')
     report['numeric_axes'].append({'dataset':id,'x':x,'y':y,'series':series,'checks':checks})
    await sel(page,'chart','line');await sel(page,'scale','linear');await sel(page,'series','')
    await page.screenshot(path=OUT/(id+'-numeric-line.png'),full_page=True)
   # Original M01: separate reference, three unused Y choices, both scales.
   await page.locator('#reset').click();await sel(page,'dataset','constant-fibers');await ready(page,'constant-fibers')
   for k,v in [('n','2'),('p','1'),('q','1'),('H','6')]:await page.locator('[data-filter='+k+']').select_option(v)
   sample=sorted([r for r in RECORDS['constant-fibers'] if (r['n'],r['p'],r['q'],r['H'])==(2,1,1,6)],key=lambda r:r['record_id'])
   assert len(sample)==39 and Counter(r['count'] for r in sample)=={'1':34,'2':4,'7':1}
   await sel(page,'x','count');await sel(page,'series','');await sel(page,'chart','histogram')
   for y in ['c','count','minimum_height']:
    await page.locator('#y').evaluate('(el,v)=>{el.value=v;el.dispatchEvent(new Event("change"))}',y)
    assert await page.locator('#y').is_disabled()
    for scale in ['linear','log']:
     await sel(page,'scale',scale);g=await inspect(page,sample,'histogram','count',y,'count',log=scale=='log');report['M01'].append({'y':y,'scale':scale,'geometry':g})
   await page.screenshot(path=OUT/'M01.png',full_page=True)
   # M02 original and exact integer export/range behavior.
   await sel(page,'dataset','forward-inverse');await ready(page,'forward-inverse');await sel(page,'chart','scatter');await sel(page,'scale','linear')
   await page.locator('[data-filter=n]').select_option('64');await page.locator('[data-filter=task]').select_option('single_power_preimage');await sel(page,'series','');await sel(page,'x','c');await sel(page,'y','inverse_seconds')
   one=[r for r in RECORDS['forward-inverse'] if r['n']==64 and r['task']=='single_power_preimage'];assert len(one)==1 and one[0]['c']==str(7**64)
   g=await inspect(page,one,'scatter','c','inverse_seconds','inverse_seconds');assert float(g['points'][0]['cx'])==505 and float(g['points'][0]['cy'])==190
   report['M02']={'c':str(7**64),'geometry':g}
   await page.screenshot(path=OUT/'M02.png',full_page=True);await page.close()
   # Independent population > cap: 8,123 rows, 3,207 exact groups.
   large=synthetic([(str(i%3207),[None,'0','-37','unused-text'][i%4],str(i%3)) for i in range(8123)])
   for i,r in enumerate(large):r['n']=(i%3207)%3
   m,b=fixture(rows=large);page=await open_page(m,b);await ready(page,'constant-fibers');await sel(page,'x','c');await sel(page,'chart','histogram');await sel(page,'series','n')
   await sel(page,'scale','log');g=await inspect(page,large,'histogram','c','count','minimum_height','n',True)
   expected=ref(large,'histogram','c','count','minimum_height','n',True)
   assert len(expected['groups'])==3207 and sum(d['frequency'] for d in expected['groups'].values())==8123
   report['population']={'rows':8123,'groups':3207,'drawn':2500,'omitted':707,'frequency_sum':8123,'geometry':g}
   await page.locator('#query').fill('unused-text');subset=[r for r in large if 'unused-text' in dump(r).lower()]
   await inspect(page,subset,'histogram','c','count','minimum_height','n',True)
   report['population']['explicit_filter_rows']=len(subset);await page.screenshot(path=OUT/'population.png',full_page=True);await page.close()
   # Boundary fixtures: real values can repeat without merging records/groups.
   cases={
    'positive_huge_single':[(str(13**97),str(13**97),str(13**97))],
    'negative_huge_single':[('-'+str(13**97),'-'+str(13**97),'-'+str(13**97))],
    'zero':[(0,0,0)],'all_identical':[(str(17**71),str(17**71),str(17**71))]*4,
    'rounded_distinct':[(str(2**53+1),'3','3'),(str(2**53),'1','1'),(str(2**53+2),'2','2')],
    'opposite_extreme':[('-1e308','-1e308','-1e308'),('0','0','0'),('1e308','1e308','1e308')],
    'tiny_positive':[('5e-324','5e-324','5e-324'),('1e-323','1e-323','1e-323'),('2e-323','2e-323','2e-323')],
    'mixed_orders':[('1e-300','1e-300','1e-300'),('1','1','1'),('1e300','1e300','1e300')],
    'missing_invalid_outside':[(None,None,None),('bad','bad','bad'),('9'*401,'9'*401,'9'*401),('1','1','1'),('0','0','0'),('-1','-1','-1')],
    'missing_x_and_series':[(None,'1','1'),('1','2','2'),('1','3','3'),('2','4','4')],
   }
   for name,values in cases.items():
    rs=synthetic(values);m,b=fixture(rows=rs);page=await open_page(m,b);await ready(page,'constant-fibers');await sel(page,'series','');await sel(page,'x','c');await sel(page,'y','count');await sel(page,'chart','heatmap');await sel(page,'z','minimum_height')
    checks=[]
    for chart in ['scatter','line','heatmap','histogram']:
     await sel(page,'chart',chart)
     for scale in ['linear','log']:
      await sel(page,'scale',scale);g=await inspect(page,rs,chart,'c','count','minimum_height','',scale=='log')
      checks.append({'chart':chart,'scale':scale,'geometry':g})
    if name=='rounded_distinct':
     await sel(page,'sort','c');await page.locator('#tbody tr').first.click();assert json.loads(await page.locator('#detail').inner_text())['c']==str(2**53)
     await page.locator('#cmin').fill(str(2**53+1));await page.locator('#cmax').fill(str(2**53+1));exact=[json.loads(t) for t in (await download(page,'json-export',OUT/'exact-integer.jsonl')).splitlines()]
     assert len(exact)==1 and exact[0]['c']==str(2**53+1)
     await download(page,'export',OUT/'exact-integer.csv')
    report['boundaries'].append({'fixture':name,'checks':checks});await page.close()
   # A nonzero decimal below Number range stays distinct from genuine zero.
   rs=synthetic([('1','1e-400','1'),('2','0','1'),('3','-1','1'),('4','5e-324','1'),('5','1e400','1'),('6','bad','1'),('7',None,'1')])
   m,b=fixture(rows=rs);page=await open_page(m,b);await ready(page,'constant-fibers');await sel(page,'series','');await sel(page,'x','c');await sel(page,'y','count');await sel(page,'chart','heatmap');await sel(page,'z','minimum_height')
   checks=[]
   for chart in ['scatter','line','heatmap','histogram']:
    await sel(page,'chart',chart)
    for scale in ['linear','log']:
     await sel(page,'scale',scale);g=await inspect(page,rs,chart,'c','count','minimum_height','',scale=='log')
     if chart!='histogram':
      assert 'Y: Number範囲外（underflow） 1点' in g['notice'] and 'Y: Number範囲外（overflow） 1点' in g['notice']
      if scale=='log':assert 'Y: 対数ゼロ 1点' in g['notice'] and 'Y: 対数負値 1点' in g['notice']
     checks.append({'chart':chart,'scale':scale,'geometry':g})
   report['underflow']={'checks':checks};await page.screenshot(path=OUT/'underflow-classified.png',full_page=True);await page.close()
   # Validate saved-view contracts before any state becomes exportable.
   page=await open_page();await ready(page,'constant-fibers')
   obs=json.loads(await download(page,'save-view',OUT/'valid-view.json'));valid_view=obs['view'];await page.close()
   invalid=[]
   for name,change in [('version',lambda v:v.update(version=99)),('missing-version',lambda v:v.pop('version')),('dataset',lambda v:v.update(dataset='unknown')),
     ('chart',lambda v:v.update(chart='unknown')),('scale',lambda v:v.update(scale='unknown')),('x',lambda v:v.update(x='unknown')),('y',lambda v:v.update(y='')),
     ('z',lambda v:v.update(z=None)),('series',lambda v:v.update(series='unknown')),('sort',lambda v:v.update(sort='unknown')),('descending',lambda v:v.update(descending='false')),
     ('query',lambda v:v.update(query=7)),('filter-shape',lambda v:v.update(filters=[])),('filter-field',lambda v:v.update(filters={'unknown':''})),('filter-value',lambda v:v.update(filters={'n':'99999'})),
     ('filter-type',lambda v:v.update(filters={'n':2})),('range-format',lambda v:v.update(cmin='1e2')),('range-inverted',lambda v:v.update(cmin='2',cmax='1')),
     ('selected-missing',lambda v:v.update(selected_record_id='unknown')),('selected-excluded',lambda v:v.update(query='not-present')),
     ('provenance',lambda v:v['provenance'].update(dataset_sha256='0'*64)),('provenance-schema',lambda v:v['provenance'].update(schema_version='99')),
     ('unknown-field',lambda v:v.update(unknown=True))]:
    v=copy.deepcopy(valid_view);change(v);invalid.append((name,v))
   invalid.append(('nonobject',[1]))
   for name,v in invalid:
    page=await open_page(hashstate=v);await page.wait_for_function("document.getElementById('row-count').textContent==='読込み失敗'")
    assert await page.locator('#save-view').is_disabled() and await page.locator('#tbody tr').count()==0
    report['view_mutations'].append({'fixture':name,'error':await page.locator('#error').inner_text()});await page.close()
   for name,raw in [('malformed-json','%7Bbroken'),('malformed-encoding','%')]:
    page=await open_page();await ready(page,'constant-fibers');await page.goto(url+'#'+raw);await page.reload()
    await page.wait_for_function("document.getElementById('row-count').textContent==='読込み失敗'")
    assert await page.locator('#save-view').is_disabled()
    report['view_mutations'].append({'fixture':name,'error':await page.locator('#error').inner_text()});await page.close()
   # Ascending/descending labels, actual record order and persisted state agree.
   page=await open_page();await ready(page,'constant-fibers');direction_checks=[]
   for descending in [True,False]:
    await page.locator('#direction').click();assert await page.locator('#direction').inner_text()==('降順 ↑' if descending else '昇順 ↓')
    expected=sorted(RECORDS['constant-fibers'],key=lambda r:r['record_id'],reverse=descending)[0]
    await page.locator('#tbody tr').first.click();assert json.loads(await page.locator('#detail').inner_text())==expected
    await page.reload();await ready(page,'constant-fibers');assert await page.locator('#direction').inner_text()==('降順 ↑' if descending else '昇順 ↓')
    assert json.loads(await page.locator('#detail').inner_text())==expected
    saved=json.loads(await download(page,'save-view',OUT/('descending.json' if descending else 'ascending.json')))
    assert saved['view']['descending']==descending and saved['view']['selected_record_id']==expected['record_id']
    await sel(page,'dataset','forward-cost');await ready(page,'forward-cost');assert await page.locator('#direction').inner_text()==('降順 ↑' if descending else '昇順 ↓')
    await page.locator('#tbody tr').first.click();assert json.loads(await page.locator('#detail').inner_text())['record_id']==sorted(r['record_id'] for r in RECORDS['forward-cost'])[(-1 if descending else 0)]
    await sel(page,'dataset','constant-fibers');await ready(page,'constant-fibers');direction_checks.append({'descending':descending,'restored_and_switched':True})
   report['direction']=direction_checks
   legacy=copy.deepcopy(valid_view);legacy.pop('provenance');page2=await open_page(hashstate=legacy);await ready(page2,'constant-fibers');assert '保存条件に来歴なし' in await page2.locator('#description').inner_text();await page2.close();await page.close()
   # Adversarial data contracts (separate from malformed views).
   bad=[]
   for key,value in [('implementation_sha','f'*40),('input_hash','a'*64),('schema_version','x')]:
    m,b=fixture();m[key]=value;bad.append(('header-'+key,m,b,None))
   m,b=fixture();m['implementation_sha']='f'*40;m['input_hash']='a'*64;bad.append(('original-combined-provenance',m,b,None))
   for name,change in [
    ('unsupported-spec',lambda m,e:m['specification'].update(version='99')),
    ('duplicate-dataset-id',lambda m,e:m['datasets'][0].update(id=m['datasets'][1]['id'])),
    ('path',lambda m,e:e.update(path='forward-inverse.jsonl.gz')),
    ('csv-path',lambda m,e:e.update(csv='../foo.csv.gz')),
    ('fields-missing',lambda m,e:e['fields'].remove('input_hash')),
    ('field-wrong-type',lambda m,e:e['fields'].append(42)),
    ('duplicate-field',lambda m,e:e['fields'].append(e['fields'][0])),
    ('fields-union',lambda m,e:e['fields'].append('ghost')),
    ('entry-sha',lambda m,e:e.update(implementation_sha='f'*40)),
    ('entry-input',lambda m,e:e.update(input_hash='a'*64)),
    ('row-count',lambda m,e:(e.update(rows=e['rows']+1),m.update(total_rows=m['total_rows']+1))),
    ('hash',lambda m,e:e.update(sha256='c'*64)),
    ('compressed-bytes',lambda m,e:e.update(compressed_bytes=e['compressed_bytes']+1)),
    ('bytes',lambda m,e:e.update(bytes=e['bytes']+1)),
    ('rows-wrong-type',lambda m,e:e.update(rows='3')),
    ('input-binding',lambda m,e:m['source_hashes'].update({'powersum/search.py':'0'*64})),
    ('bad-defaults',lambda m,e:m.update(normalized_record_defaults=None)),
   ]:
    m,b=fixture();change(m,entry(m,'constant-fibers'));bad.append((name,m,b,None))
   for id in ['constant-fibers','search-results']:
    for name,change in [
     ('sha-mismatch',lambda r:r.update(implementation_sha='f'*40)),
     ('input-mismatch',lambda r:r.update(input_hash='a'*64)),
     ('sha-null',lambda r:r.update(implementation_sha=None)),
     ('input-numeric',lambda r:r.update(input_hash=9)),
     ('record-id-type',lambda r:r.update(record_id=42)),
     ('mixed-id',lambda r:r.update(record_id='other-000001')),
    ]:
     rs=copy.deepcopy(RECORDS[id]);change(rs[len(rs)//2]);m,b=fixture(id,rs);bad.append((id+'-'+name,m,b,id))
   for name,change in [('missing-sha',lambda r:r.pop('implementation_sha')),('missing-input',lambda r:r.pop('input_hash')),('mixed-experiment',lambda r:r.update(experiment_id='accepted-map')),('wrong-raw-id',lambda r:r.update(raw_data_id='constant-fibers-999999')),('duplicate-record-id',lambda r:r.update(record_id='constant-fibers-000001'))]:
    rs=copy.deepcopy(RECORDS['constant-fibers']);change(rs[0]);m,b=fixture(rows=rs);bad.append((name,m,b,None))
   for name,raw in [('nonobject',b'[]\n'),('invalid-jsonl',b'{"bad"\n'),('invalid-utf8',b'\xff\n')]:
    m,b=fixture(raw=raw);bad.append((name,m,b,None))
   m,b=fixture();e=entry(m,'constant-fibers');b[e['path']]=b'bad-gzip';e['compressed_bytes']=len(b[e['path']]);bad.append(('broken-gzip',m,b,None))
   for name,m,b,id in bad:
    page=await open_page(m,b,dataset=id);await page.wait_for_function("document.getElementById('row-count').textContent==='読込み失敗'",timeout=10000)
    error=await page.locator('#error').inner_text();assert error
    assert await page.locator('#tbody tr').count()==0 and await page.locator('#plot circle,#plot rect.point').count()==0
    for control in ['export','json-export','save-view']:assert await page.locator('#'+control).is_disabled()
    assert await page.locator('#revision').inner_text()=='—' and await page.locator('#raw-link').get_attribute('href') is None
    report['mutations'].append({'fixture':name,'rejected':True,'error':error})
    if name=='header-implementation_sha':await page.screenshot(path=OUT/'M03-rejected.png',full_page=True)
    await page.close()
   # Late A must never replace committed B, whether A succeeds or fails.
   for fail in [False,True]:
    page=await open_page();await ready(page,'constant-fibers');entered,release=threading.Event(),threading.Event()
    server.delays={'power-residues.jsonl.gz':(entered,release)}
    if fail:server.bodies={'power-residues.jsonl.gz':b'bad'}
    await sel(page,'dataset','power-residues');await asyncio.to_thread(entered.wait,10);assert entered.is_set()
    assert await page.locator('#save-view').is_disabled() and await page.locator('#tbody tr').count()==0
    assert await page.locator('#x').is_disabled() and await page.locator('#series').is_disabled()
    await page.locator('#query').fill('single_power_preimage');await page.locator('#cmin').fill('0');await sel(page,'chart','line');await sel(page,'scale','log')
    await sel(page,'dataset','forward-inverse');await ready(page,'forward-inverse')
    release.set();await page.wait_for_timeout(250);await ready(page,'forward-inverse')
    obs=json.loads(await download(page,'save-view',OUT/('late-failure.json' if fail else 'late-success.json')))
    assert obs['view']['chart']=='line' and obs['view']['scale']=='log' and obs['view']['cmin']=='0'
    assert obs['view']['query']=='single_power_preimage' and len(obs['record_ids'])==58
    assert obs['provenance']['dataset']=='forward-inverse' and all(t.startswith('forward-inverse-') for t in obs['record_ids'])
    report['races'].append({'old_failure':fail,'saved':obs,'late_result_ignored':True});await page.close()
   # Failure after a validated data snapshot clears all exportable state.
   page=await open_page();await ready(page,'constant-fibers');await page.locator('#hypothesis').fill('旧表示を保存しない')
   entered,release=threading.Event(),threading.Event();server.delays={'forward-cost.jsonl.gz':(entered,release)};server.bodies={'forward-cost.jsonl.gz':b'bad'}
   await sel(page,'dataset','forward-cost');await asyncio.to_thread(entered.wait,10)
   downloads=[];page.on('download',lambda d:downloads.append(d.suggested_filename))
   await page.locator('#save-view').evaluate('e=>e.click()');release.set();await page.wait_for_function("document.getElementById('row-count').textContent==='読込み失敗'")
   for key in ['export','json-export','save-view']:await page.locator('#'+key).evaluate('e=>e.click()')
   await page.wait_for_timeout(100);assert not downloads
   report['failed_snapshot']={'no_downloads':True,'detail':await page.locator('#detail').inner_text(),'revision':await page.locator('#revision').inner_text()};await page.close()
   page=await open_page();await ready(page,'constant-fibers');await page.locator('#tbody tr').first.click();old=json.loads(await page.locator('#detail').inner_text())['record_id']
   await page.locator('#query').fill(RECORDS['constant-fibers'][1]['record_id']);assert await page.locator('#raw-link').get_attribute('href') is None
   obs=json.loads(await download(page,'save-view',OUT/'selection-cleared.json'));assert 'selected_record_id' not in obs and old not in obs['record_ids']
   await page.locator('#cmin').fill('bad');assert await page.locator('#save-view').is_disabled();report['selection_and_invalid_filter']='PASS'
   await page.close()
   assert not report['page_errors'],report['page_errors']
   assert not LINE_ISSUES, LINE_ISSUES
   report['issues']=LINE_ISSUES
   report['source_sha256']={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [ROOT/'analysis/app.js',ROOT/'analysis/contracts.js',Path(__file__)]}
   report['status']='PASS'
  except Exception:
   report['status']='FAILED-AUDIT-ASSERTION';report['failure']=traceback.format_exc()
   try:await page.screenshot(path=OUT/'assertion-failure.png',full_page=True)
   except Exception:pass
   raise
  finally:
   report['http_requests']=server.requests
   (OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
   await context.tracing.stop(path=OUT/'trace.zip');await browser.close();server.shutdown()
 print(dump({'status':report['status'],'datasets':len(report['normal']),'boundary_cases':len(report['boundaries']),'rejected_mutations':len(report['mutations']),'transport':report['transport']}))
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--browser',required=True);ap.add_argument('--output',type=Path,required=True);asyncio.run(run(ap.parse_args()))
