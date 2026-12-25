# 차례 표시: 시작 순간과 그 뒤, 소환수·마스터·적. tn.png 생성
import subprocess,time
from playwright.sync_api import sync_playwright
import cv2,numpy as np
src=open('/home/claude/hexa-aether/index.html',encoding='utf-8').read().replace("    // 안전한 초기화","    window.__g={state,startBattle,FOE_LEVELS,camera,nextTurn};\n    // 안전한 초기화",1)
srv=subprocess.Popen(['python3','-m','http.server','8144','-d','www'],stdout=-3,stderr=-3);time.sleep(1);S=[];E=[]
try:
  with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':760},has_touch=True,service_workers='block');g=c.new_page();g.on('pageerror',lambda e:E.append(str(e)))
    g.route('**/hexa-aether/',lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8'));g.goto('http://localhost:8144/hexa-aether/');g.wait_for_timeout(1500)
    for who in('sum','mas','foe'):
      g.evaluate("who=>{const g=__g;g.startBattle({mode:'free',mapId:'plains',size:'S',shapeId:'wild',seed:5,playerMasterId:'summoner',aiMasterId:'mage',foe:g.FOE_LEVELS.easy});const s=g.state;s.battleId++;s.isBusy=false;s.units.forEach(u=>u.oaTimer=30);s.units.find(u=>who==='foe'?u.team==='ai':u.team==='player'&&(who==='mas'?u.isMaster:!u.isMaster)).oaTimer=0;g.nextTurn()}",who)
      for w in((350,1500) if who!='foe' else (60,)):
        g.wait_for_timeout(w);g.screenshot(path='tn_.png');S.append(cv2.imread('tn_.png'));print(who,w,'띠',g.evaluate("getComputedStyle(document.getElementById('turnBanner')).opacity"),g.inner_text('#turnFace'),'하단 높이',g.evaluate("document.querySelector('footer').offsetHeight"))
    b.close()
finally:srv.kill()
print('pageerror' if E else '오류 없음',E[:2]);cv2.imwrite('tn.png',np.hstack(S))
