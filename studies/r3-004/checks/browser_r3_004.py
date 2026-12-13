"""Actual HTTP/Chromium: bounded live lattice calculator, exact exports and rejection."""
import argparse,atexit,csv,io,json,socket,subprocess,sys,time
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from verification.r3_004_research import positive
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--browser-executable',required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=True);s=socket.socket();s.bind(('127.0.0.1',0));port=s.getsockname()[1];s.close();server=subprocess.Popen([sys.executable,'analysis/serve.py','--port',str(port)],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);atexit.register(lambda:server.poll() is None and server.terminate())
 for _ in range(100):
  try:
   with socket.create_connection(('127.0.0.1',port),timeout=.1):break
  except OSError:time.sleep(.05)
 report={'status':'PASS','head_sha':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'real_http':True,'cases':[],'rejections':[],'page_errors':[]}
 with sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=a.browser_executable,headless=True,args=['--no-sandbox','--disable-dev-shm-usage']);page=b.new_page(viewport={'width':1440,'height':1100});page.on('pageerror',lambda e:report['page_errors'].append(str(e)))
  page.goto(f'http://127.0.0.1:{port}/analysis/r3-004.html');page.wait_for_function('window.r34Ready===true')
  for P,p,q in [(37,2,2),(127,4,4),(37,0,0),(127,12,12)]:
   page.locator('#P').select_option(str(P));page.locator('#p').fill(str(p));page.locator('#q').fill(str(q));page.locator('#apply').click();assert page.locator('#error').inner_text()==''
   z=26 if P==37 else 107;expected={(u-x,v-y) for u,v in positive(p) for x,y in positive(q)}
   drawn=page.locator('#lattice circle').evaluate_all('(es)=>es.map(e=>[Number(e.dataset.u),Number(e.dataset.v),Number(e.dataset.residue)])');assert {(u,v) for u,v,r in drawn}==expected and all(r==(u+z*v)%P for u,v,r in drawn)
   with page.expect_download() as dl:page.locator('#csv').click()
   path=a.output/f'{P}-{p}-{q}.csv';dl.value.save_as(path);rs=list(csv.DictReader(io.StringIO(path.read_text())));assert {(int(r['u']),int(r['v'])) for r in rs}==expected
   for r in rs:
    u,v,res=int(r['u']),int(r['v']),int(r['residue']);pc=list(map(int,r['positive_counts'].split(';')));nc=list(map(int,r['negative_counts'].split(';')));c=[x-y for x,y in zip(pc,nc)];assert c[0]-c[2]==u and c[1]-c[2]==v and res==(u+z*v)%P and sum(pc)<=p and sum(nc)<=q
   with page.expect_download() as dl:page.locator('#save').click()
   path=a.output/f'{P}-{p}-{q}.json';dl.value.save_as(path);saved=json.loads(path.read_text());assert(saved['P'],saved['p'],saved['q'])==(P,p,q) and saved['family_id']==f'R34F-{P}-{(P-1)//3}'
   url=page.url;page.goto(url);page.wait_for_function('window.r34Ready===true');assert page.locator('#lattice circle').count()==len(expected)
   if p in [2,4]:page.screenshot(path=str(a.output/f'P{P}.png'),full_page=True)
   report['cases'].append({'P':P,'p':p,'q':q,'exact_points':len(expected),'CSV_exact':True,'view_restore':True})
  valid=json.loads((a.output/'37-2-2.json').read_text())
  for kind in ['wrong_subject','wrong_source','boolean','out_of_bounds','extra']:
   bad=dict(valid)
   if kind=='wrong_subject':bad['family_id']='R34F-127-42'
   if kind=='wrong_source':bad['input_hash']='0'*64
   if kind=='boolean':bad['p']=True
   if kind=='out_of_bounds':bad['p']=100
   if kind=='extra':bad['extra']=1
   page.locator('#observation').fill(json.dumps(bad));page.locator('#restore').click();assert page.locator('#error').inner_text() and page.locator('#lattice circle').count()==0 and page.locator('#save').is_disabled() and page.locator('#csv').is_disabled()
   with page.expect_download() as no: # recovery provides a known valid export
    page.locator('#observation').fill(json.dumps(valid));page.locator('#restore').click();assert page.locator('#error').inner_text()=='';page.locator('#save').click()
   no.value.save_as(a.output/f'recovered-{kind}.json');report['rejections'].append({'kind':kind,'cleared':True,'save_disabled':True,'recovered':True})
  assert not report['page_errors'];report['browser']=b.version;b.close()
 server.terminate();server.wait(timeout=5);(a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
