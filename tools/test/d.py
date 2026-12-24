import subprocess,time
from playwright.sync_api import sync_playwright
src=open('/home/claude/hexa-aether/index.html',encoding='utf-8').read().replace('KO_WAIT = 1300','KO_WAIT = 0').replace("    // 안전한 초기화","    window.__g={state,startBattle,FOE_LEVELS,CAMPAIGN_STAGES,checkVictory};\n    // 안전한 초기화",1)
srv=subprocess.Popen(['python3','-m','http.server','8130','-d','www'],stdout=-3,stderr=-3);time.sleep(1)
import cv2,numpy as np
try:
  with sync_playwright() as p:
    b=p.chromium.launch();n=0;E=[]
    def mk(w,h):
        c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=1.5,has_touch=True,service_workers='block');g=c.new_page()
        g.on('pageerror',lambda e:E.append(str(e)));g.route('**/hexa-aether/',lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8'));g.goto('http://localhost:8130/hexa-aether/');g.wait_for_timeout(1500);return g
    g=mk(390,760)
    def go(sid,me,g=g):g.evaluate("([i,m])=>{const s=__g.CAMPAIGN_STAGES.find(x=>x.id===i);__g.startBattle({mode:'campaign',stageId:i,mapId:s.mapId,size:'S',shapeId:s.shapes,foe:s.foe,playerMasterId:m,aiMasterId:s.bossId})}",[sid,me]);g.wait_for_timeout(600)
    S=[]
    def shot(g=g):
        global n;n+=1;g.screenshot(path=f'd{n}.png');S.append(f'd{n}.png')
    go('stage_7','summoner');shot();g.touchscreen.tap(195,200);g.wait_for_timeout(500);shot();g.tap('#dlgNextBtn');g.wait_for_timeout(300);print('closed',not g.is_visible('#dialogueOverlay'),'turn',g.evaluate("!!__g.state.activeId"))
    go('stage_12','ranger');shot();g.tap('#dlgNextBtn');g.tap('#dlgNextBtn');g.wait_for_timeout(500);shot();g.tap('#dlgSkipBtn')
    g.evaluate("()=>{__g.state.units.find(u=>u.isMaster&&u.team==='player').hp=0;__g.checkVictory()}");g.wait_for_timeout(300);shot()
    # 모든 캐릭터 반신 확인
    for m in('warlord','thief','paladin','mage','assassin','eclipse'):
        go('stage_1',m);g.tap('#dlgNextBtn');g.tap('#dlgNextBtn');g.wait_for_timeout(500);shot()
    f=mk(1280,720);go('stage_3','eclipse',f);f.tap('#dlgNextBtn');f.wait_for_timeout(500);f.screenshot(path='dw.png')
    g.reload();g.wait_for_timeout(1200);g.evaluate("document.getElementById('page-title').click();document.getElementById('introSkip').click();document.querySelector('[data-page-to=campaign]').click()");g.wait_for_timeout(300);shot();g.tap('[data-stage=stage_2]');g.wait_for_timeout(300);shot()
    print(E);b.close()
finally:srv.kill()
I=[cv2.resize(cv2.imread(f),(390,760),interpolation=cv2.INTER_AREA) for f in S]
cv2.imwrite('dA.png',np.hstack(I[:5]));cv2.imwrite('dB.png',np.hstack([np.hstack([i[:560] for i in I[5:11]])]));cv2.imwrite('dC.png',np.hstack(I[11:]))
