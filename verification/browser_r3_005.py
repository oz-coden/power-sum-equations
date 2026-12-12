"""Two new observations in the unchanged R3-004 lattice teaching interface."""
import argparse,atexit,collections,csv,gzip,io,json,pathlib,socket,subprocess,sys,time
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from verification.r3_005_view import validate_pair,validate_view
from verification.r3_005_m01_fixtures import mutations
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--browser-executable',required=True);ap.add_argument('--output',type=pathlib.Path,required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=True);s=socket.socket();s.bind(('127.0.0.1',0));port=s.getsockname()[1];s.close();server=subprocess.Popen([sys.executable,'analysis/serve.py','--port',str(port)],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);atexit.register(lambda:server.poll()is None and server.terminate())
 for _ in range(100):
  try:
   with socket.create_connection(('127.0.0.1',port),timeout=.1):break
  except OSError:time.sleep(.05)
 data=[json.loads(l) for l in gzip.decompress((ROOT/'datasets/r3-005/collisions.jsonl.gz').read_bytes()).splitlines()];gallery=json.loads((ROOT/'research/r3-005/gallery-observations.json').read_text());report={'status':'PASS','head_sha':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'real_http':True,'views':[],'page_errors':[],'m01_contract':[]}
 with sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=a.browser_executable,headless=True,args=['--no-sandbox','--disable-dev-shm-usage']);page=b.new_page(viewport={'width':1440,'height':1100});page.on('pageerror',lambda e:report['page_errors'].append(str(e)));page.goto(f'http://127.0.0.1:{port}/analysis/r3-004.html');page.wait_for_function('window.r34Ready===true')
  for M,p,q in [(37,3,3),(127,6,6)]:
   row=next(r for r in data if(r['M'],r['p'],r['q'])==(M,p,q));page.locator('#P').select_option(str(M));page.locator('#p').fill(str(p));page.locator('#q').fill(str(q));page.locator('#apply').click();assert page.locator('#error').inner_text()==''
   with page.expect_download() as dl:page.locator('#save').click()
   path=a.output/f'{M}-{p}-{q}.json';dl.value.save_as(path);view=json.loads(path.read_text());assert view['generation_sha']=='1f69708f6406769a4436f4a8737f5c9777807af7' # old live-example provenance retained
   with page.expect_download() as dl:page.locator('#csv').click()
   path=a.output/f'{M}-{p}-{q}.csv';dl.value.save_as(path);n=validate_pair(path.read_bytes(),view,(M,p,q));rs=list(csv.DictReader(io.StringIO(path.read_text())));C=collections.Counter(int(r['residue']) for r in rs);hist=[M-len(C),*[sum(t==j for t in C.values()) for j in [1,2,3]]];assert hist==row['histogram'] and n==row['points']
   drawn=page.locator('#lattice circle').evaluate_all('(es)=>es.map(e=>[Number(e.dataset.u),Number(e.dataset.v),Number(e.dataset.residue)])');assert set(map(tuple,drawn))=={(int(r['u']),int(r['v']),int(r['residue'])) for r in rs}
   url=page.url;page.goto(url);page.wait_for_function('window.r34Ready===true');assert page.locator('#lattice circle').count()==n
   other=next(v for v in gallery if v['P']!=M)
   for kind,bad,ui_valid in mutations(view,other):
    try:validate_view(bad);python_valid=True
    except ValueError:python_valid=False
    assert python_valid==ui_valid
    page.locator('#observation').fill(json.dumps(bad));page.locator('#restore').click()
    if ui_valid:
     assert page.locator('#error').inner_text()=='' and not page.locator('#save').is_disabled()
    else:
     assert page.locator('#error').inner_text() and page.locator('#lattice circle').count()==0 and page.locator('#save').is_disabled() and page.locator('#csv').is_disabled()
    page.locator('#observation').fill(json.dumps(view));page.locator('#restore').click();assert page.locator('#error').inner_text()=='' and page.locator('#lattice circle').count()==n and not page.locator('#save').is_disabled()
    report['m01_contract'].append({'P':M,'kind':kind,'UI_accepts':ui_valid,'Python_view_accepts':python_valid,'saved_slot_accepts':False,'recovered':True,'reason':'valid standalone view; saved slot/CSV differs' if ui_valid else 'invalid standalone view'})
   page.screenshot(path=str(a.output/f'P{M}.png'),full_page=True)
   report['views'].append({'family_id':row['family_id'],'record_id':row['record_id'],'P':M,'p':p,'q':q,'points':n,'histogram':hist,'CSV_semantic':True,'restore':True,'live_source':'R3-004 independently recomputed example','new_data_source':row['implementation_sha']})
  assert not report['page_errors'];report['browser']=b.version;b.close()
 server.terminate();server.wait(timeout=5);(a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
