# 출시용 1부 판(play/): 2부 자료 없음, 5장까지, 완결 화면, 2부 예고, 감독 모드 잠김, 저장 분리. p1.png 생성
import subprocess,time
from playwright.sync_api import sync_playwright
import cv2,numpy as np
subprocess.run(['python3','/home/claude/hexa-aether/tools/build_release.py'],check=True)
src=open('/home/claude/hexa-aether/play/index.html',encoding='utf-8').read().replace('KO_WAIT = 2700','KO_WAIT = 300').replace("    // 안전한 초기화","    window.__g={state,startBattle,meta,settings,CAMPAIGN_STAGES,openPage,hurt,checkVictory,stageBattle,saveMeta};\n    // 안전한 초기화",1)
srv=subprocess.Popen(['python3','-m','http.server','8161','-d','/home/claude/t/www'],stdout=-3,stderr=-3);time.sleep(1);S=[];E=[];M=[]
def chk(n,v,x=''):print('ok  ' if v else 'FAIL',n,x)
try:
  with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':760},has_touch=True);g=c.new_page();g.on('pageerror',lambda e:E.append(str(e)));g.on('response',lambda r:M.append(r.url) if r.status>=400 else 0)
    g.route('**/hexa-aether/play/',lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8'));U='http://localhost:8161/hexa-aether/play/';g.goto(U);g.evaluate("localStorage.setItem('hexa_aether_p1_settings','{\"introSeen\":true}')");g.reload();g.wait_for_timeout(1500)
    shot=lambda:(g.screenshot(path='p1_.png'),S.append(cv2.imread('p1_.png')))
    chk('5장',g.evaluate("__g.CAMPAIGN_STAGES.length")==5);g.evaluate("__g.openPage('menu')");g.wait_for_timeout(400);shot();g.tap('#menuCoach',force=True);chk('감독 모드 잠김',g.is_visible('#page-menu') and '2부' in g.inner_text('#menuCoachNote'))
    g.evaluate("()=>{const g=__g;g.meta.cleared=g.CAMPAIGN_STAGES.slice(0,4).map(x=>x.id);g.saveMeta();g.openPage('campaign')}");g.wait_for_timeout(300);g.evaluate("document.getElementById('soonCard').scrollIntoView()");g.wait_for_timeout(200);shot()
    g.evaluate("()=>{const g=__g;document.getElementById('hubModal').classList.add('hidden');g.startBattle({...g.stageBattle(g.CAMPAIGN_STAGES[4]),playerMasterId:'summoner'})}");g.wait_for_timeout(300);g.tap('#dlgSkipBtn');g.wait_for_timeout(500)
    g.evaluate("()=>{const g=__g;g.state.battleId+=0;g.hurt(g.state.units.find(u=>u.isMaster&&u.team==='ai'),99);g.checkVictory()}")
    g.wait_for_timeout(700)
    for _ in range(12):
        if g.is_visible('#resultModal'):break
        for q in('#dlgSkipBtn','#joinOk','#boonCards button'):
            if g.is_visible(q):g.tap(q);g.wait_for_timeout(300);break
        g.wait_for_timeout(200)
    shot();chk('1부 완결',g.inner_text('#resTitle')=='1부 완결!');g.tap('#resNextBtn');g.wait_for_timeout(500);shot();chk('2부 예고',g.is_visible('#soonCard') and '똑같은 얼굴' in g.inner_text('#soonCard'))
    g.evaluate("__g.openPage('settings')");chk('설정',g.is_hidden('#assetRow') and '1부' in g.inner_text('#verText'));chk('저장 분리',g.evaluate("Object.keys(localStorage).every(k=>k.startsWith('hexa_aether_p1_'))"),g.evaluate("Object.keys(localStorage).join()"))
    chk('빠진 파일 없음',not [m for m in M if 'favicon' not in m],M[:3]);b.close()
finally:srv.kill()
print('pageerror' if E else '오류 없음',E[:2]);cv2.imwrite('p1.png',np.hstack(S))
