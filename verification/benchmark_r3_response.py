"""Compare eight normal views at the audited and corrected sources with pinned Chromium."""
import argparse,json,socket,subprocess,sys,tempfile,time,tarfile,io,statistics
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--browser-executable',required=True);ap.add_argument('--output',required=True,type=Path);a=ap.parse_args();results={};presets=json.loads((ROOT/'research/r3-001/presets.json').read_text())
 with tempfile.TemporaryDirectory() as td,sync_playwright() as p:
  old=Path(td)/'audited';old.mkdir();data=subprocess.check_output(['git','archive','10bbcd933c3727a399db7c33afb7e8b8b237914e'],cwd=ROOT);tarfile.open(fileobj=io.BytesIO(data)).extractall(old,filter='data');browser=p.chromium.launch(executable_path=a.browser_executable,headless=True,args=['--no-sandbox','--enable-precise-memory-info'])
  for label,root in [('audited',old),('corrected',ROOT)]:
   sock=socket.socket();sock.bind(('127.0.0.1',0));port=sock.getsockname()[1];sock.close();server=subprocess.Popen([sys.executable,'analysis/serve.py','--port',str(port)],cwd=root,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
   try:
    for _ in range(200):
     try:s=socket.create_connection(('127.0.0.1',port),.1);s.close();break
     except OSError:time.sleep(.02)
    values=[]
    for preset in presets:
     ctx=browser.new_context();page=ctx.new_page();start=time.perf_counter();page.goto(f'http://127.0.0.1:{port}/analysis/r3-001.html'+preset['url'].split('r3-001.html')[1]);page.wait_for_function('window.observatoryReady===true',timeout=60000);assert not page.locator('#error').inner_text();values.append({'id':preset['id'],'seconds':time.perf_counter()-start,'js_heap_used_bytes':page.evaluate('performance.memory.usedJSHeapSize')});ctx.close()
    results[label]={'views':values,'median_seconds':statistics.median(v['seconds'] for v in values),'max_seconds':max(v['seconds'] for v in values),'max_js_heap_used_bytes':max(v['js_heap_used_bytes'] for v in values)}
   finally:server.terminate();server.wait()
  results.update(status='PASS',browser=browser.version,measurement='single-run wall navigation-to-ready; per-page JS heap, not process RSS or virtual memory');browser.close()
 a.output.write_text(json.dumps(results,indent=2));print(json.dumps(results))
if __name__=='__main__':main()
