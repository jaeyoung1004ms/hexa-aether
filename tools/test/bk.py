# 앱에 넣는 판(app/www): 뒤로 가기, 넣은 글꼴, 바깥 주소로 나가지 않음
import subprocess,time
from playwright.sync_api import sync_playwright
R='/home/claude/hexa-aether';W='/home/claude/t/appwww'
subprocess.run(['python3',R+'/tools/build_release.py',W],check=True)
src=open(W+'/index.html',encoding='utf-8').read().replace("    // 안전한 초기화","    window.__g={state,startBattle,openPage,get page(){return page}};\n    // 안전한 초기화",1)
srv=subprocess.Popen(['python3','-m','http.server','8162','-d',W],stdout=-3,stderr=-3);time.sleep(1);E=[];X=[];M=[]
def chk(n,v,x=''):print('ok  ' if v else 'FAIL',n,x)
try:
  with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':760},has_touch=True);g=c.new_page();g.on('pageerror',lambda e:E.append(str(e)));g.on('request',lambda r:X.append(r.url) if 'localhost:8162' not in r.url and not r.url.startswith(('data:','blob:')) else 0);g.on('response',lambda r:M.append(r.url) if r.status>=400 and 'favicon' not in r.url else 0)
    g.add_init_script("window.__exit=0;window.Capacitor={Plugins:{App:{addListener:(n,f)=>{window.__back=f},exitApp:()=>{window.__exit++}}}}")
    U='http://localhost:8162/';g.route(U,lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8'));g.goto(U);g.wait_for_timeout(1500)
    back=lambda:(g.evaluate("__back()"),g.wait_for_timeout(250));P=lambda:g.evaluate("__g.page");hub=lambda:g.is_visible('#hubModal')
    print('첫 화면',P());g.evaluate("__g.openPage('intro')");back();chk('인트로 건너뜀',P()=='menu')
    for x in('chars','campaign','free','shop','settings'):
        g.evaluate(f"__g.openPage('{x}')");back();chk(x+' → 메뉴',P()=='menu' and hub())
    back();chk('한 번은 안내만',g.evaluate("__exit")==0 and g.is_visible('#appToast'));g.screenshot(path='bk.png');back();chk('두 번이면 종료',g.evaluate("__exit")==1)
    g.evaluate("()=>{__g.startBattle({mode:'free',mapId:'plains',size:'S',playerMasterId:'summoner',aiMasterId:'warlord'})}");g.wait_for_timeout(2500)
    if g.is_visible('#dialogueOverlay'):g.tap('#dlgSkipBtn');g.wait_for_timeout(400)
    chk('전투 시작',not hub());g.evaluate("()=>{__g.state.summonDefId='gnome'}");back();chk('소환 고르기 취소',g.evaluate("__g.state.summonDefId")is None and not hub())
    g.evaluate("document.getElementById('summonMenu').classList.remove('hidden')");back();chk('소환 창 닫음',g.is_hidden('#summonMenu') and not hub())
    back();chk('전투 → 메뉴',hub() and P()=='menu');back();chk('메뉴 → 전투',not hub() and g.evaluate("__exit")==1)
    chk('글꼴',g.evaluate("[400,500,700,900].filter(w=>[...document.fonts].some(f=>f.weight==w&&f.status=='loaded')).length")>=2,g.evaluate("[...document.fonts].filter(f=>f.status=='loaded').map(f=>f.weight).join()"))
    chk('바깥 접속 없음',not X,X[:3]);chk('없는 파일 없음',not M,M[:5]);chk('오류 없음',not E,E[:3])
finally:srv.terminate()
