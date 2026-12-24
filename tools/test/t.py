import subprocess,time,re
from playwright.sync_api import sync_playwright
def serve():
    p=subprocess.Popen(['python3','-m','http.server','8123','-d','www'],stdout=-3,stderr=-3);time.sleep(1);return p
srv=serve(); U='http://localhost:8123/hexa-aether/'
try:
  with sync_playwright() as p:
    b=p.chromium.launch(); c=b.new_context(viewport={'width':390,'height':844},device_scale_factor=1,has_touch=True)
    g=c.new_page(); errs=[]
    g.on('pageerror',lambda e:errs.append(str(e))); g.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
    g.goto(U); g.evaluate("caches.open('somi-test')"); g.evaluate("caches.open('hexa-aether-v0')")
    g.wait_for_timeout(4000)
    print('online',g.inner_text('#assetCountMini'),g.evaluate("(async()=>{const o={};for(const k of await caches.keys())o[k]=(await (await caches.open(k)).keys()).length;return o})()"))
    miss=g.evaluate("""()=>{const css=[...document.styleSheets].flatMap(s=>{try{return [...s.cssRules]}catch{return[]}});const t=JSON.stringify(css.map(r=>r.cssText)).replace(/\\\\/g,'');
      const src=document.documentElement.outerHTML+[...document.scripts].map(s=>s.text).join();const set=new Set();for(const m of src.matchAll(/class(?:Name)?=["'`]([^"'`]*)/g))m[1].split(/\\s+/).forEach(x=>x&&!/[${}?]/.test(x)&&set.add(x));return [...set].filter(x=>!t.includes('.'+x))}""")
    print('no css:',miss); g.screenshot(path='a.png')
    print('online errs',[e[:150] for e in errs]); errs.clear()
    srv.kill(); srv.wait(); c.set_offline(True)
    g.reload(); g.wait_for_timeout(2500); print('offline',g.inner_text('#assetCountMini'))
    g.evaluate("document.getElementById('page-title').click();document.getElementById('introSkip').click();document.querySelector('[data-page-to=free]').click();document.getElementById('pageGo').click();document.getElementById('pageGo').click()"); g.wait_for_timeout(2500)
    g.screenshot(path='b.png')
    for i in range(3):
        g.evaluate("document.getElementById('endTurnBtn').click()"); g.wait_for_timeout(3500)
    g.screenshot(path='c.png'); print('offline errs',[e[:150] for e in errs]); c.set_offline(False); srv=serve()
    # 새 배포가 바로 보이는지
    n=g.evaluate("(async()=>{const c=await caches.open('hexa-aether-v1');await c.put('./',new Response('OLD',{headers:{'content-type':'text/html'}}));})()")
    g.goto(U); print('update ok', 'OLD'!=g.inner_text('body').strip())
    b.close()
finally: srv.kill()
import cv2,numpy as np
cv2.imwrite('abc.png',np.hstack([cv2.imread(f) for f in('a.png','b.png','c.png')]))
