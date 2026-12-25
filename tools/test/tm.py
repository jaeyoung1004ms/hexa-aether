# 맵 4종 전투 화면. tm.png 생성
import subprocess,time
from playwright.sync_api import sync_playwright
import cv2,numpy as np
src=open('/home/claude/hexa-aether/index.html',encoding='utf-8').read().replace("    // 안전한 초기화","    window.__g={state,startBattle,FOE_LEVELS,camera,nextTurn};\n    // 안전한 초기화",1)
srv=subprocess.Popen(['python3','-m','http.server','8148','-d','/home/claude/t/www'],stdout=-3,stderr=-3);time.sleep(1);S=[]
try:
  with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':640,'height':760},service_workers='block');g=c.new_page()
    g.route('**/hexa-aether/',lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8'));g.goto('http://localhost:8148/hexa-aether/');g.wait_for_timeout(1500)
    for m in('plains','sky_spire','canyon','eclipse_ruins'):
      g.evaluate("m=>{const g=__g;g.startBattle({mode:'free',mapId:m,size:'S',shapeId:'round',seed:11,playerMasterId:'warlord',aiMasterId:'mage',foe:g.FOE_LEVELS.easy});g.state.battleId++;g.camera.zoom=1.1}",m);g.wait_for_timeout(2500);g.screenshot(path='tm_.png');S.append(cv2.imread('tm_.png'))
    b.close()
finally:srv.kill()
cv2.imwrite('tm.png',np.vstack([np.hstack(S[:2]),np.hstack(S[2:])]))
