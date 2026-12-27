# 옛 그림을 저장해 둔 폰이 새 배포를 처음 열 때 바로 새 그림이 나오는지
import subprocess,time,os,shutil,hashlib
from playwright.sync_api import sync_playwright
R='/home/claude/hexa-aether';W='/tmp/ar_www';H=W+'/hexa-aether';shutil.rmtree(W,ignore_errors=True);os.makedirs(H)
subprocess.run(f'git -C {R} archive 49d1835 index.html play sw.js manifest.json tailwind.css icons assets | tar x -C {H}',shell=True,check=True)
SRV='''import http.server,sys
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a):super().__init__(*a,directory=sys.argv[1])
    def end_headers(s):s.send_header('Cache-Control','max-age=%s'%(2 if s.path.endswith('/') else 600));super().end_headers()
http.server.ThreadingHTTPServer(('',8183),H).serve_forever()'''
srv=subprocess.Popen(['python3','-c',SRV,W],stdout=-3,stderr=-3);time.sleep(1);U='http://localhost:8183/hexa-aether/';bad=0
JS="""async()=>{const g=[...document.documentElement.innerHTML.matchAll(/assets\\/portraits\\/\\$\\{key\\}\\.webp[^`"']*/g)][0][0].replace('${key}','ella');const b=await (await fetch(new URL('./'+g,document.baseURI))).arrayBuffer();return [g,b.byteLength]}"""
try:
  with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context();g=c.new_page();g.goto(U);g.wait_for_timeout(5000);old=g.evaluate(JS);g.goto(U+'play/');g.wait_for_timeout(800)
    for f in('index.html','play','sw.js','tailwind.css','assets'):subprocess.run(['rm','-rf',f'{H}/{f}']);subprocess.run(['cp','-r',f'{R}/{f}',f'{H}/{f}'])
    time.sleep(2.5) # 화면 파일은 보관 시간이 지난 뒤(실제 10분), 그림은 아직 저장된 상태
    n=os.path.getsize(R+'/assets/portraits/ella.webp')
    for path in('play/',''):
        g.goto(U+path);g.wait_for_timeout(300);v=g.evaluate(JS);ok=v[1]==n and old[1]!=n;bad+=not ok;print('ok  ' if ok else 'FAIL','새 배포 첫 방문에 새 그림',path or '전체판',old,v)
    # 새 서비스 워커부터는 보관 시간 안이라도 바로 새 화면
    g.wait_for_timeout(4000);g.goto(U+'play/');h=f'{H}/play/index.html';t=open(h,encoding='utf-8').read().replace('</body>','<i id="fresh"></i></body>');open(h,'w',encoding='utf-8').write(t);g.goto(U+'?x');g.goto(U+'play/');ok=g.evaluate("!!document.getElementById('fresh')");bad+=not ok;print('ok  ' if ok else 'FAIL','배포 직후에도 새 화면')
    b.close()
finally:srv.kill()
raise SystemExit(bad>0)
