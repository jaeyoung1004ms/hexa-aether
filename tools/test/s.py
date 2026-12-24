import subprocess,time
from playwright.sync_api import sync_playwright
src=open('/home/claude/hexa-aether/index.html',encoding='utf-8').read().replace('KO_WAIT = 1300','KO_WAIT = 0').replace("    // 안전한 초기화","    window.__g={state,startBattle,FOE_LEVELS,camera,unitCenter,getSummonableTiles,hexToPixel,updateHUD,nextTurn};\n    // 안전한 초기화",1)
srv=subprocess.Popen(['python3','-m','http.server','8127','-d','www'],stdout=-3,stderr=-3);time.sleep(1)
try:
  with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':760},device_scale_factor=2,has_touch=True,service_workers='block');g=c.new_page();E=[]
    g.on('pageerror',lambda e:E.append(str(e)));g.route('**/hexa-aether/',lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8'));g.goto('http://localhost:8127/hexa-aether/');g.wait_for_timeout(1500)
    pos="([q,r,up])=>{const t=__g.state.map.get(q+','+r),p=__g.hexToPixel(q,r,t.height),c=document.getElementById('hexCanvas').getBoundingClientRect();return [c.left+c.width/2+__g.camera.x+p.x*__g.camera.zoom,c.top+c.height/2+__g.camera.y+(p.y-(up||0))*__g.camera.zoom]}"
    g.evaluate("()=>{const g=__g;g.startBattle({mode:'free',mapId:'plains',size:'M',shapeId:'wild',seed:5,playerMasterId:'summoner',aiMasterId:'mage',foe:g.FOE_LEVELS.easy});const s=g.state;s.battleId++;s.isBusy=false;s.units.forEach(u=>u.oaTimer=30);s.units.find(u=>u.isMaster&&u.team==='player').oaTimer=0;s.playerMp=14;g.nextTurn()}")
    g.wait_for_timeout(1200);g.screenshot(path='c1.png');vis=lambda i:g.is_visible(i)
    print('menu auto',vis('#commandMenu'))
    m=g.evaluate("()=>{const u=__g.state.units.find(u=>u.isMaster&&u.team==='player');return [u.q,u.r,15]}");x,y=g.evaluate(pos,m)
    g.touchscreen.tap(x,y);g.wait_for_timeout(200);print('tap hides',not vis('#commandMenu'));g.touchscreen.tap(x,y);g.wait_for_timeout(200);print('tap shows',vis('#commandMenu'))
    g.tap('#unitInfoBtn');print('info',vis('#infoCard'));g.touchscreen.tap(x,y);g.wait_for_timeout(200)
    g.tap('#summonBtn');g.wait_for_timeout(200);g.tap('#summonGrid button:nth-child(2)');g.wait_for_timeout(300);g.screenshot(path='c2.png');print('go',g.inner_text('#summonGo'))
    g.evaluate("document.getElementById('summonDetail').scrollTop=9999");g.wait_for_timeout(200);g.screenshot(path='c3.png')
    g.tap('#summonGrid button:nth-child(4)');print('go',g.inner_text('#summonGo'));g.evaluate("__g.state.playerMp=3");g.tap('#summonGrid button:nth-child(4)');print('poor',g.inner_text('#summonGo'),g.is_disabled('#summonGo'));g.evaluate("__g.state.playerMp=14")
    g.tap('#summonGrid button:nth-child(2)');n=g.evaluate("__g.state.units.length");g.tap('#summonGo');g.wait_for_timeout(900);g.screenshot(path='c4.png');print('placing menu hidden',not vis('#commandMenu'),g.inner_text('#selectedInfo'))
    t=g.evaluate("()=>{const t=__g.getSummonableTiles('player')[0];return [t.q,t.r,0]}");g.touchscreen.tap(*g.evaluate(pos,t));g.wait_for_timeout(400);print('summoned',g.evaluate("__g.state.units.length")-n,g.evaluate("__g.state.playerMp"),'menu back',vis('#commandMenu'))
    g.evaluate("__g.state.playerMp=4;__g.updateHUD()");g.tap('#skillBtn');g.wait_for_timeout(300);print('skill mp',g.evaluate("__g.state.playerMp"),'disabled',g.is_disabled('#skillBtn'))
    # 화면 가장자리
    g.evaluate("()=>{const u=__g.state.units.find(u=>u.id===__g.state.activeId),c=__g.unitCenter(u);__g.camera.targetX=150-c.x;__g.camera.targetY=-c.y}");g.wait_for_timeout(1200);bx=g.locator('#commandMenu').bounding_box();print('edge box',bx,E)
    v=c.new_page();v.set_viewport_size({'width':1280,'height':800});v.route('**/hexa-aether/',lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8'));v.goto('http://localhost:8127/hexa-aether/');v.wait_for_timeout(1200);v.evaluate("()=>{const g=__g;g.startBattle({mode:'free',mapId:'plains',size:'M',shapeId:'wild',seed:5,playerMasterId:'thief',aiMasterId:'mage',foe:g.FOE_LEVELS.easy})}");v.wait_for_timeout(1500);v.click('#summonBtn');v.wait_for_timeout(300);v.screenshot(path='c5.png')
    b.close()
finally:srv.kill()
import cv2,numpy as np
cv2.imwrite('c.png',np.hstack([cv2.resize(cv2.imread(f'c{i}.png'),(507,988),interpolation=cv2.INTER_AREA) for i in(1,2,3,4)]))
